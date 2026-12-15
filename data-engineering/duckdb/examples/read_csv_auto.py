from pathlib import Path
import duckdb
def main() -> None:
    path = Path("_tmp_d.csv"); path.write_text("sku,qty\nA,1\nB,2\n", encoding="utf-8")
    n = duckdb.connect().execute(f"SELECT COUNT(*) FROM read_csv_auto('{path.as_posix()}')").fetchone()[0]
    path.unlink(missing_ok=True); print(n); assert n == 2; print("PASS")
if __name__ == "__main__": main()
