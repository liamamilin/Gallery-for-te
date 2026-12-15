from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "textbox.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower():
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(pick_blank(prs))
    box = slide.shapes.add_textbox(Inches(1), Inches(1.5), Inches(7), Inches(1))
    box.text_frame.text = "这是文本框中的说明文字"
    box.text_frame.paragraphs[0].font.size = Pt(18)
    prs.save(OUT)
    texts = [s.text_frame.text for s in Presentation(str(OUT)).slides[-1].shapes if s.has_text_frame]
    assert any("文本框" in t for t in texts)
    print("textbox text ok")
    print("PASS")
if __name__ == "__main__":
    main()
