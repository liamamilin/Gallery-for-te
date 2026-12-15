from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "rect.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower():
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(pick_blank(prs))
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2), Inches(2), Inches(3), Inches(1.5))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(0x2A, 0x6F, 0xDB)
    prs.save(OUT)
    assert len(list(Presentation(str(OUT)).slides[-1].shapes)) >= 1
    print("shapes_auto>=1")
    print("PASS")
if __name__ == "__main__":
    main()
