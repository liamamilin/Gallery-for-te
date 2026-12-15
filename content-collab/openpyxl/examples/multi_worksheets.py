from pathlib import Path
from openpyxl import Workbook, load_workbook
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "multi.xlsx"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.active.title = "数据"
    wb.create_sheet("汇总")
    wb["数据"]["A1"] = 1
    wb["汇总"]["A1"] = "=数据!A1"
    wb.save(OUT)
    names = load_workbook(OUT).sheetnames
    assert names == ["数据", "汇总"]
    print(f"sheets={names}")
    print("PASS")
if __name__ == "__main__":
    main()
