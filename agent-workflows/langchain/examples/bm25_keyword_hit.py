"""bm25-keyword-hit: BM25 exact error-code lookup from local markdown (no chat/embed model)."""

from __future__ import annotations

from pathlib import Path

from langchain_core.documents import Document

from _bm25_local import bm25_search

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "bm25-keyword-hit" / "error_codes.md"
QUERY = "ERR-4021"


def load_code_docs(path: Path) -> list[Document]:
    docs: list[Document] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("ERR-"):
            continue
        code, _, rest = line.partition(" ")
        docs.append(Document(page_content=line, metadata={"id": code, "detail": rest.strip()}))
    if not docs:
        raise ValueError(f"No ERR-* lines found in {path}")
    return docs


def main() -> None:
    docs = load_code_docs(FIXTURE)
    hits = bm25_search(docs, QUERY, k=1)
    top = hits[0]
    print(top.metadata["id"], top.page_content)
    if QUERY not in top.page_content and top.metadata["id"] != QUERY:
        raise SystemExit(f"Expected keyword hit for {QUERY}, got {top.metadata['id']}")


if __name__ == "__main__":
    main()
