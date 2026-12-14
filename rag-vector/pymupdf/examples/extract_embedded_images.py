"""列出并导出页面嵌入图片。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "fixtures" / "images_out"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(ensure_sample_pdf())
    page = doc[0]
    images = page.get_images(full=True)
    print(f"image_count={len(images)}")
    assert len(images) >= 1
    xref = images[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    out = OUT_DIR / f"img_{xref}.png"
    pix.save(out)
    print(f"saved {out} size={out.stat().st_size}")
    assert out.exists()
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
