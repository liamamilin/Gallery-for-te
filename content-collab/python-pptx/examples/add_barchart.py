from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.util import Inches
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "chart.pptx"
def pick_blank(prs):
    for layout in prs.slide_layouts:
        if "blank" in (layout.name or "").lower():
            return layout
    return prs.slide_layouts[min(6, len(prs.slide_layouts) - 1)]
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    slide = prs.slides.add_slide(pick_blank(prs))
    data = CategoryChartData()
    data.categories = ["Q1", "Q2", "Q3"]
    data.add_series("销量", (12, 18, 15))
    slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(1), Inches(1), Inches(7), Inches(4.5), data)
    prs.save(OUT)
    chart = next(s.chart for s in Presentation(str(OUT)).slides[-1].shapes if s.has_chart)
    print(f"chart series={chart.series[0].name}")
    print("PASS")
if __name__ == "__main__":
    main()
