"""读取 PDF 目录（TOC / bookmarks）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf


def main() -> None:
    doc = fitz.open(ensure_sample_pdf())
    toc = doc.get_toc()
    print("toc=", toc)
    assert isinstance(toc, list) and len(toc) >= 2
    assert toc[0][1] == "Intro"
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
