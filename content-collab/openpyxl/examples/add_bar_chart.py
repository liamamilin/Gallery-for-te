from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, Reference
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "chart.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws.append(["季度", "销量"])
    for row in [("Q1", 12), ("Q2", 18), ("Q3", 15)]:
        ws.append(list(row))
    chart = BarChart()
    chart.title = "销量"
    data = Reference(ws, min_col=2, min_row=1, max_row=4)
    cats = Reference(ws, min_col=1, min_row=2, max_row=4)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "E2")
    wb.save(OUT)
    assert len(load_workbook(OUT).active._charts) >= 1
    print("charts=1")
    print("PASS")
if __name__ == "__main__":
    main()
