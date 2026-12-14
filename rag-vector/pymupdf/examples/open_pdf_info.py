"""打开 PDF 并打印页数与基础信息。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf


def main() -> None:
    path = ensure_sample_pdf()
    doc = fitz.open(path)
    print(f"file={path.name} pages={doc.page_count} is_pdf={doc.is_pdf}")
    print(f"metadata_title={doc.metadata.get('title')!r}")
    assert doc.page_count >= 2
    assert doc.is_pdf
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
