from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "created.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws["A1"] = "hello"
    wb.save(OUT)
    assert load_workbook(OUT)["Sheet"]["A1"].value == "hello" or load_workbook(OUT).active["A1"].value == "hello"
    val = load_workbook(OUT).active["A1"].value
    print(f"A1={val}")
    print("PASS")
if __name__ == "__main__":
    main()
