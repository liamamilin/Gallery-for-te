import csv
from pathlib import Path
def main() -> None:
    p = Path("_tmp.csv")
    with p.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["sku", "qty"], ["A", "1"], ["B", "2"]])
    with p.open(newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    p.unlink(missing_ok=True); assert rows[1] == ["A", "1"]; print("PASS")
if __name__ == "__main__": main()
