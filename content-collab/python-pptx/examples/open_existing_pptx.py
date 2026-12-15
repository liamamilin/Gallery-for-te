from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "open_me.pptx"


def main():
    SRC.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "可打开的文件"
    prs.save(SRC)
    loaded = Presentation(str(SRC))
    n_slides = len(loaded.slides)
    n_shapes = sum(len(s.shapes) for s in loaded.slides)
    assert n_slides >= 1
    print(f"slides={n_slides} shapes={n_shapes}")
    print("PASS")


if __name__ == "__main__":
    main()
