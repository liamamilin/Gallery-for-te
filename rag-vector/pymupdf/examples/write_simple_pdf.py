"""用 PyMuPDF 从零写出一份简易 PDF。"""
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "written_simple.pdf"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Hello from write_simple_pdf", fontsize=14)
    doc.save(OUT)
    doc.close()
    doc2 = fitz.open(OUT)
    text = doc2[0].get_text()
    assert "Hello from write_simple_pdf" in text
    print(f"wrote {OUT} pages={doc2.page_count}")
    doc2.close()
    print("PASS")


if __name__ == "__main__":
    main()
