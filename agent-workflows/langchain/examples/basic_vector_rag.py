"""basic-vector-rag: load local markdown → split → embed → retrieve → answer with local 9B."""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from _gallery_runtime import apply_ollama_env

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "fixtures" / "basic-vector-rag"
QUERY = "How many days do I have to return an unused item?"


def load_markdown_docs(folder: Path) -> list[Document]:
    docs: list[Document] = []
    for path in sorted(folder.glob("*.md")):
        docs.append(
            Document(
                page_content=path.read_text(encoding="utf-8"),
                metadata={"source": path.name, "path": str(path)},
            )
        )
    if not docs:
        raise FileNotFoundError(f"No markdown files under {folder}")
    return docs


def main() -> None:
    cfg = apply_ollama_env()
    raw_docs = load_markdown_docs(FIXTURES)
    splitter = RecursiveCharacterTextSplitter(chunk_size=280, chunk_overlap=40)
    chunks = splitter.split_documents(raw_docs)
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"c{i}"

    embeddings = OpenAIEmbeddings(
        model=cfg["OPENAI_EMBED_MODEL"],
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
        check_embedding_ctx_length=False,
    )
    store = InMemoryVectorStore(embeddings)
    store.add_documents(chunks)

    hits = store.similarity_search(QUERY, k=3)
    context = "\n\n".join(
        f"[{d.metadata['chunk_id']}|{d.metadata['source']}] {d.page_content}" for d in hits
    )

    llm = ChatOpenAI(
        model=cfg["OPENAI_MODEL"],
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
        temperature=0,
        timeout=300,
        max_tokens=256,
        extra_body={"think": False},
    )
    answer = llm.invoke(
        "Answer using only the context. Be concise.\n\n"
        f"Context:\n{context}\n\nQuestion: {QUERY}"
    )

    print("=== retrieved ===")
    for d in hits:
        print(f"- {d.metadata['chunk_id']} ({d.metadata['source']}): {d.page_content[:120]!r}")
    print("=== answer ===")
    print(answer.content)


if __name__ == "__main__":
    main()
