"""load-pdf-pages-local: 自写 BaseLoader + pypdf，按页加载文本层 PDF 并保留 page 元数据。"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

from langchain_core.document_loaders import BaseLoader
from langchain_core.documents import Document
from pypdf import PdfReader


class LocalPdfPagesLoader(BaseLoader):
    """Thin page-mode PDF loader. Avoids deprecated langchain_community.PyPDFLoader."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)

    def lazy_load(self) -> Iterator[Document]:
        reader = PdfReader(str(self.file_path))
        for index, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            yield Document(
                page_content=text,
                metadata={
                    "source": str(self.file_path.resolve()),
                    "page": index,
                },
            )


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    pdf = root / "fixtures" / "load-pdf-pages-local" / "sample-pages.pdf"
    if not pdf.is_file():
        raise SystemExit(f"缺少 fixture: {pdf}")

    docs = list(LocalPdfPagesLoader(pdf).lazy_load())
    print(f"pages={len(docs)}")
    for doc in docs:
        preview = " ".join(doc.page_content.split())[:80]
        print(f"page={doc.metadata['page']} {preview}")


if __name__ == "__main__":
    main()
