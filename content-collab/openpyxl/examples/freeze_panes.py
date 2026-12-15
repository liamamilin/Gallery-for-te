from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "freeze.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws["A1"] = "表头"
    for i in range(2, 30):
        ws[f"A{i}"] = i
    ws.freeze_panes = "A2"
    wb.save(OUT)
    assert str(load_workbook(OUT).active.freeze_panes) == "A2"
    print("freeze=A2")
    print("PASS")
if __name__ == "__main__":
    main()
