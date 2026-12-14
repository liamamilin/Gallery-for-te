"""executemany 批量插入。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t(x INT)")
    con.executemany("INSERT INTO t VALUES (?)", [(i,) for i in range(3)])
    con.commit()
    n = con.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    print(f"count={n}")
    assert n == 3
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

