"""hybrid-bm25-vector-rrf: BM25 + vector retrieval fused with Reciprocal Rank Fusion."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

from _bm25_local import bm25_search
from _gallery_runtime import apply_ollama_env

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "fixtures" / "hybrid-bm25-vector-rrf" / "corpus.md"
QUERY = "ERR-4021 payment declined"
K = 3


def reciprocal_rank_fusion(rankings: list[list[str]], rank_constant: int = 60) -> list[str]:
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for rank, document_id in enumerate(dict.fromkeys(ranking), start=1):
            scores[document_id] += 1.0 / (rank_constant + rank)
    return sorted(scores, key=lambda document_id: (-scores[document_id], document_id))


def load_docs(path: Path) -> list[Document]:
    md = path.read_text(encoding="utf-8")
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=[("#", "h1"), ("##", "h2")])
    chunks = splitter.split_text(md)
    docs: list[Document] = []
    for i, chunk in enumerate(chunks):
        doc_id = f"d{i}"
        text = chunk.page_content
        if "ERR-4021" in text:
            doc_id = "err-4021"
        elif "ERR-2209" in text:
            doc_id = "err-2209"
        elif "thirty days" in text.lower() or "unused" in text.lower():
            doc_id = "returns-para"
        elif "tracking" in text.lower():
            doc_id = "tracking-para"
        elif "barcode" in text.lower():
            doc_id = "unrelated"
        docs.append(
            Document(
                page_content=text,
                metadata={**chunk.metadata, "id": doc_id, "source": path.name},
            )
        )
    return docs


def main() -> None:
    cfg = apply_ollama_env()
    docs = load_docs(CORPUS)
    by_id = {d.metadata["id"]: d for d in docs}

    bm25_hits = bm25_search(docs, QUERY, k=K)
    bm25_ids = [d.metadata["id"] for d in bm25_hits]

    embeddings = OpenAIEmbeddings(
        model=cfg["OPENAI_EMBED_MODEL"],
        base_url=cfg["OPENAI_API_BASE"],
        api_key=cfg["OPENAI_API_KEY"],
        check_embedding_ctx_length=False,
    )
    store = InMemoryVectorStore(embeddings)
    store.add_documents(docs)
    vector_hits = store.similarity_search(QUERY, k=K)
    vector_ids = [d.metadata["id"] for d in vector_hits]

    fused = reciprocal_rank_fusion([bm25_ids, vector_ids])[:K]

    print("=== bm25 ===")
    print(bm25_ids)
    print("=== vector ===")
    print(vector_ids)
    print("=== rrf_top ===")
    for doc_id in fused:
        snippet = by_id[doc_id].page_content.replace("\n", " ")[:100]
        print(f"- {doc_id}: {snippet}")


if __name__ == "__main__":
    main()
