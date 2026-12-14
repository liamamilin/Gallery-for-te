"""在首页 search_for 关键字并打印命中矩形。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf


def main() -> None:
    doc = fitz.open(ensure_sample_pdf())
    page = doc[0]
    hits = page.search_for("VECTOR_SEARCH_TOKEN")
    print(f"hits={len(hits)}")
    for r in hits:
        print(f"  rect={tuple(r)}")
    assert len(hits) >= 1
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
