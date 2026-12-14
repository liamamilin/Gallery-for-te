"""Internal helper imported by examples — not a gallery case."""
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "fixtures" / "sample.pdf"
PNG = ROOT / "fixtures" / "_dot.png"


def ensure_sample_pdf() -> Path:
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 16, 16), 0)
    pix.set_rect(pix.irect, (255, 0, 0))
    pix.save(PNG)
    doc = fitz.open()
    page = doc.new_page(width=595, height=842)
    page.insert_text((72, 72), "PyMuPDF Gallery Sample", fontsize=16)
    page.insert_text((72, 110), "Keyword: VECTOR_SEARCH_TOKEN", fontsize=12)
    page.insert_text((72, 140), "第二页将在下一页。", fontsize=12)
    page.insert_image(fitz.Rect(72, 200, 136, 264), filename=str(PNG))
    page2 = doc.new_page(width=595, height=842)
    page2.insert_text((72, 72), "Page Two Content", fontsize=14)
    doc.set_metadata(
        {
            "title": "Gallery Sample PDF",
            "author": "gallery-bot",
            "subject": "",
            "keywords": "",
            "creator": "pymupdf-gallery",
            "producer": "pymupdf-gallery",
        }
    )
    doc.set_toc([[1, "Intro", 1], [1, "Page Two", 2]])
    if FIXTURE.exists():
        FIXTURE.unlink()
    doc.save(FIXTURE)
    doc.close()
    return FIXTURE
