import csv
from pathlib import Path
def main() -> None:
    p = Path("_tmp_q.csv")
    with p.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f, quoting=csv.QUOTE_MINIMAL).writerow(["Ada, Lin", "1"])
    with p.open(newline="", encoding="utf-8") as f:
        row = next(csv.reader(f))
    p.unlink(missing_ok=True); assert row[0] == "Ada, Lin"; print("PASS")
if __name__ == "__main__": main()
