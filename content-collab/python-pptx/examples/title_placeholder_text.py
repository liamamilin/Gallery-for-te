from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "title_slide.pptx"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    # 标题版式通常是 layouts[0]
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "季度汇报"
    if len(slide.placeholders) > 1:
        slide.placeholders[1].text = "内容协作"
    prs.save(OUT)
    re = Presentation(str(OUT))
    assert re.slides[0].shapes.title.text == "季度汇报"
    print(f"title={re.slides[0].shapes.title.text}")
    print("PASS")


if __name__ == "__main__":
    main()
