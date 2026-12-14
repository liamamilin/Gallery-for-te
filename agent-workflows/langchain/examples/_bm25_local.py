"""Local BM25 helpers without langchain-community (sunset)."""

from __future__ import annotations

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi


def _tokenize(text: str) -> list[str]:
    return text.lower().split()


def bm25_search(docs: list[Document], query: str, k: int = 4) -> list[Document]:
    if not docs:
        return []
    corpus = [_tokenize(d.page_content) for d in docs]
    bm25 = BM25Okapi(corpus)
    scores = bm25.get_scores(_tokenize(query))
    ranked = sorted(range(len(docs)), key=lambda i: scores[i], reverse=True)
    return [docs[i] for i in ranked[:k] if scores[i] > 0] or [docs[ranked[0]]]
