from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "fixtures" / "sample.xlsx"
def main():
    SRC.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws["A1"] = "alpha"; ws["B2"] = 42
    wb.save(SRC)
    loaded = load_workbook(SRC).active
    assert loaded["A1"].value == "alpha" and loaded["B2"].value == 42
    print(f"A1={loaded['A1'].value} B2={loaded['B2'].value}")
    print("PASS")
if __name__ == "__main__":
    main()
