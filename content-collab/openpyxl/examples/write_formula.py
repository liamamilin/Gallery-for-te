from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "formula.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws["A1"] = 3; ws["B1"] = 5
    ws["C1"] = "=A1+B1"
    wb.save(OUT)
    val = load_workbook(OUT).active["C1"].value
    assert val == "=A1+B1"
    print(f"C1={val}")
    print("PASS")
if __name__ == "__main__":
    main()
