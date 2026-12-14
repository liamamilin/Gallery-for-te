"""agentic-rag-retrieve-tool: create_agent decides whether to call a BM25 retrieve tool."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_core.documents import Document
from langchain_core.messages import AIMessage, ToolMessage
from langchain_text_splitters import MarkdownHeaderTextSplitter

from _bm25_local import bm25_search
from _gallery_runtime import apply_ollama_env, chat_model_string

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "fixtures" / "agentic-rag-retrieve-tool" / "policy.md"

DOCS: list[Document] = []


def load_chunks(path: Path) -> list[Document]:
    md = path.read_text(encoding="utf-8")
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "h1")])
    chunks = splitter.split_text(md)
    docs: list[Document] = []
    for i, chunk in enumerate(chunks):
        header = str(chunk.metadata.get("h1", f"section-{i}")).strip() or f"section-{i}"
        docs.append(
            Document(
                page_content=chunk.page_content,
                metadata={"id": f"c{i}", "section": header, "source": path.name},
            )
        )
    return docs


@tool(response_format="content_and_artifact")
def retrieve(query: str):
    """Search the local policy knowledge base for passages relevant to the query.
    Use this for return/shipping/warranty questions. Skip for pure chitchat."""
    hits = bm25_search(DOCS, query, k=3)
    if not hits:
        return "No relevant passages found.", []
    serialized = "\n\n".join(
        f"[{d.metadata['id']}|{d.metadata['section']}] {d.page_content}" for d in hits
    )
    return serialized, hits


def retrieve_called(messages: list) -> bool:
    for msg in messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                if name == "retrieve":
                    return True
        if isinstance(msg, ToolMessage) and msg.name == "retrieve":
            return True
    return False


def run_once(agent, question: str, label: str) -> None:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    messages = result["messages"]
    called = retrieve_called(messages)
    print(f"=== {label} ===")
    print(f"question: {question}")
    print(f"retrieve_called: {called}")
    print(f"answer: {messages[-1].content}")


def main() -> None:
    global DOCS
    apply_ollama_env()
    DOCS = load_chunks(POLICY)
    if not DOCS:
        raise SystemExit(f"No chunks loaded from {POLICY}")

    agent = create_agent(
        model=chat_model_string(),
        tools=[retrieve],
        system_prompt=(
            "You help with a small e-commerce policy knowledge base.\n"
            "For questions about returns, shipping, or warranty, you MUST call retrieve "
            "and ground your answer in the returned passages.\n"
            "For greetings or unrelated chitchat, answer briefly WITHOUT calling retrieve.\n"
            "Keep answers short in English."
        ),
    )

    run_once(
        agent,
        "How many days do I have to return an unused item?",
        "knowledge",
    )
    run_once(agent, "Hi, how are you today?", "chitchat")


if __name__ == "__main__":
    main()
