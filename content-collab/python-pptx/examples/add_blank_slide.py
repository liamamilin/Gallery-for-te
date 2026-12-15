from pathlib import Path
from pptx import Presentation
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "blank_slide.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower() or "空白" in (layout.name or ""):
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    before = len(prs.slides)
    layout = pick_blank(prs)
    prs.slides.add_slide(layout)
    assert len(prs.slides) == before + 1
    prs.save(OUT)
    print(f"slides={len(prs.slides)} layout={layout.name}")
    print("PASS")
if __name__ == "__main__":
    main()
