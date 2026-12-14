"""读取并更新 PDF metadata。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "meta_updated.pdf"


def main() -> None:
    src = ensure_sample_pdf()
    doc = fitz.open(src)
    meta = dict(doc.metadata)
    print("before title=", meta.get("title"))
    meta["title"] = "Updated Gallery Title"
    meta["subject"] = "pymupdf-gallery"
    doc.set_metadata(meta)
    doc.save(OUT)
    doc.close()
    doc2 = fitz.open(OUT)
    print("after title=", doc2.metadata.get("title"))
    assert doc2.metadata.get("title") == "Updated Gallery Title"
    assert doc2.metadata.get("subject") == "pymupdf-gallery"
    doc2.close()
    print("PASS")


if __name__ == "__main__":
    main()
