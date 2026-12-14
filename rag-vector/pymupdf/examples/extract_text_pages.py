"""按页抽取纯文本。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf


def main() -> None:
    doc = fitz.open(ensure_sample_pdf())
    texts = []
    for i, page in enumerate(doc):
        t = page.get_text("text").strip()
        texts.append(t)
        print(f"--- page {i} ---")
        print(t[:200])
    assert "PyMuPDF Gallery Sample" in texts[0]
    assert "Page Two Content" in texts[1]
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
