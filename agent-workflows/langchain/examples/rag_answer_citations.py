"""rag-answer-citations: vector retrieve → JSON answer → assert sources ⊆ retrieved ids.

Local qwen3.5 thinking models may hang on with_structured_output tool-calling;
this script asks for plain JSON and validates with Pydantic instead.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter
from pydantic import BaseModel, Field, ValidationError

from _gallery_runtime import apply_ollama_env

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "fixtures" / "rag-answer-citations" / "policy.md"
QUERY = "What is the return window?"


class Answer(BaseModel):
    answer: str = Field(description="Short answer grounded in the retrieved passages")
    sources: list[str] = Field(description="Source ids without brackets, subset of retrieved ids")


def load_chunks(path: Path) -> list[Document]:
    md = path.read_text(encoding="utf-8")
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "h1"), ("##", "h2")])
    chunks = splitter.split_text(md)
    docs: list[Document] = []
    for i, chunk in enumerate(chunks):
        text = chunk.page_content
        source_id = f"s{i}"
        lower = text.lower()
        header = " ".join(str(chunk.metadata.get(k, "")) for k in ("h1", "h2")).lower()
        if "return" in lower or "returns" in header:
            source_id = "ret"
        elif "tracking" in lower or "shipping" in header:
            source_id = "ship"
        elif "warranty" in lower or "warranty" in header:
            source_id = "war"
        docs.append(
            Document(
                page_content=text,
                metadata={**chunk.metadata, "id": source_id, "source": path.name},
            )
        )
    return docs


def parse_answer(text: str) -> Answer:
    raw = text.strip()
    if raw.startswith("```"):
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
    match = re.search(r"\{.*\}", raw, flags=re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in model output: {text!r}")
    try:
        return Answer.model_validate(json.loads(match.group(0)))
    except (json.JSONDecodeError, ValidationError) as exc:
        raise ValueError(f"Invalid Answer JSON: {match.group(0)!r}") from exc


def main() -> None:
    cfg = apply_ollama_env()
    docs = load_chunks(POLICY)

    embeddings = OpenAIEmbeddings(
        model=cfg["OPENAI_EMBED_MODEL"],
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
        check_embedding_ctx_length=False,
    )
    store = InMemoryVectorStore(embeddings)
    store.add_documents(docs)

    hits = store.similarity_search(QUERY, k=2)
    retrieved_ids = {d.metadata["id"] for d in hits}
    passages = "\n".join(f"[{d.metadata['id']}] {d.page_content}" for d in hits)

    llm = ChatOpenAI(
        model=cfg["OPENAI_MODEL"],
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
        temperature=0,
        timeout=300,
        max_tokens=256,
        extra_body={"think": False},
    )
    message = llm.invoke(
        "Use only the supplied passages. Reply with ONE JSON object only, "
        'keys: "answer" (string) and "sources" (array of source ids without brackets). '
        "If unsupported, say so and return an empty sources array.\n"
        f"{passages}\nQuestion: {QUERY}"
    )
    answer = parse_answer(str(message.content))

    unknown = set(answer.sources) - retrieved_ids
    if unknown:
        raise ValueError(f"Answer cited unknown source IDs: {sorted(unknown)}")

    print("=== retrieved_ids ===")
    print(sorted(retrieved_ids))
    print("=== answer ===")
    print(answer.model_dump_json())
    print("=== citation_check ===")
    print("ok: sources ⊆ retrieved")


if __name__ == "__main__":
    main()
