from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]
PNG = ROOT / "fixtures" / "demo.png"
OUT = ROOT / "fixtures" / "picture.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower():
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (120, 80), (40, 120, 200)).save(PNG)
    prs = Presentation()
    slide = prs.slides.add_slide(pick_blank(prs))
    pic = slide.shapes.add_picture(str(PNG), Inches(1), Inches(1.5), width=Inches(3))
    assert pic.width > 0
    prs.save(OUT)
    print("picture ok")
    print("PASS")
if __name__ == "__main__":
    main()
