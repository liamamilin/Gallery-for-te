from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "blank.pptx"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    # python-pptx 1.x：新建后 slides 为空，需显式 add_slide
    prs.slides.add_slide(prs.slide_layouts[6] if len(prs.slide_layouts) > 6 else prs.slide_layouts[0])
    prs.save(OUT)
    re = Presentation(str(OUT))
    assert len(re.slides) >= 1
    print(f"wrote {OUT} slides={len(re.slides)}")
    print("PASS")


if __name__ == "__main__":
    main()
