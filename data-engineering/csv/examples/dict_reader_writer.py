import csv
from pathlib import Path
def main() -> None:
    p = Path("_tmp_d.csv"); fields = ["sku", "qty"]
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerow({"sku": "A", "qty": "2"})
    with p.open(newline="", encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    p.unlink(missing_ok=True); assert row["qty"] == "2"; print("PASS")
if __name__ == "__main__": main()
