from pathlib import Path
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "notes.pptx"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    slide.shapes.title.text = "有备注的页"
    slide.notes_slide.notes_text_frame.text = "请强调进度风险"
    prs.save(OUT)
    text = Presentation(str(OUT)).slides[0].notes_slide.notes_text_frame.text
    assert "进度风险" in text
    print(f"notes={text}")
    print("PASS")


if __name__ == "__main__":
    main()
