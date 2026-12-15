from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "dims.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws["A1"] = "宽列"
    ws.row_dimensions[1].height = 22
    ws.column_dimensions["A"].width = 18
    wb.save(OUT)
    ws2 = load_workbook(OUT).active
    assert ws2.row_dimensions[1].height == 22
    assert ws2.column_dimensions["A"].width == 18
    print("row1=22 colA=18")
    print("PASS")
if __name__ == "__main__":
    main()
