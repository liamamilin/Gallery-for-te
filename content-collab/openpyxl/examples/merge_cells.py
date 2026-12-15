from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "merged.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active
    ws.merge_cells("A1:C1")
    ws["A1"] = "跨列标题"
    wb.save(OUT)
    ranges = list(load_workbook(OUT).active.merged_cells.ranges)
    assert any(str(r) == "A1:C1" for r in ranges)
    print("merged A1:C1")
    print("PASS")
if __name__ == "__main__":
    main()
