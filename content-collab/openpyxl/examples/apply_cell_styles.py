from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "styled.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws["A1"] = "表头"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].fill = PatternFill("solid", fgColor="D9E8FB")
    wb.save(OUT)
    cell = load_workbook(OUT).active["A1"]
    assert cell.font.bold
    print("styled A1 bold")
    print("PASS")
if __name__ == "__main__":
    main()
