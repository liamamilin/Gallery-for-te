import csv
from pathlib import Path
def main() -> None:
    p = Path("_tmp_b.csv")
    with p.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["h"], ["1"], ["2"], ["3"]])
    with p.open(newline="", encoding="utf-8") as f:
        n = sum(1 for _ in f)
    p.unlink(missing_ok=True); assert n == 4; print("PASS")
if __name__ == "__main__": main()
