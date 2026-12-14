"""用 get_text('dict') 拿到块级结构并统计。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pymupdf as fitz
from _make_fixture import ensure_sample_pdf


def main() -> None:
    doc = fitz.open(ensure_sample_pdf())
    d = doc[0].get_text("dict")
    blocks = d.get("blocks", [])
    text_blocks = [b for b in blocks if b.get("type") == 0]
    img_blocks = [b for b in blocks if b.get("type") == 1]
    print(f"text_blocks={len(text_blocks)} image_blocks={len(img_blocks)}")
    assert len(text_blocks) >= 1
    # 拼接第一文本块的 spans
    spans = []
    for line in text_blocks[0].get("lines", []):
        for sp in line.get("spans", []):
            spans.append(sp.get("text", ""))
    joined = "".join(spans)
    print("first_block_text=", joined[:80])
    assert "PyMuPDF" in joined or "Gallery" in joined
    doc.close()
    print("PASS")


if __name__ == "__main__":
    main()
