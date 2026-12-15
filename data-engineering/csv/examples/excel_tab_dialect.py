import csv
from pathlib import Path
def main() -> None:
    p = Path("_tmp.tsv")
    with p.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, dialect="excel-tab").writerow(["a", "b"])
    with p.open(newline="", encoding="utf-8") as f:
        row = next(csv.reader(f, dialect="excel-tab"))
    p.unlink(missing_ok=True); assert row == ["a", "b"]; print("PASS")
if __name__ == "__main__": main()
