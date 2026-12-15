from pathlib import Path
import duckdb
def main() -> None:
    path = Path("_tmp_d.parquet"); con = duckdb.connect()
    con.execute("CREATE TABLE t AS SELECT * FROM (VALUES (1),(2)) v(id)")
    con.execute(f"COPY t TO '{path.as_posix()}' (FORMAT PARQUET)")
    n = con.execute(f"SELECT COUNT(*) FROM read_parquet('{path.as_posix()}')").fetchone()[0]
    path.unlink(missing_ok=True); print(n); assert n == 2; print("PASS")
if __name__ == "__main__": main()
