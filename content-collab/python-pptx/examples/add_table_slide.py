from pathlib import Path
from pptx import Presentation
from pptx.util import Inches
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "table.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower():
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(pick_blank(prs))
    table = slide.shapes.add_table(3, 2, Inches(1), Inches(1.5), Inches(6), Inches(2)).table
    table.cell(0, 0).text = "项目"
    table.cell(0, 1).text = "状态"
    table.cell(1, 0).text = "调研"
    table.cell(1, 1).text = "完成"
    table.cell(2, 0).text = "案例"
    table.cell(2, 1).text = "进行中"
    prs.save(OUT)
    t = next(s.table for s in Presentation(str(OUT)).slides[-1].shapes if s.has_table)
    assert len(t.rows) == 3 and t.cell(0, 0).text == "项目"
    print("table 3x2 cell00=项目")
    print("PASS")
if __name__ == "__main__":
    main()
