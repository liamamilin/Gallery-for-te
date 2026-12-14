"""连接上下文自动 commit。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t(x INT)")
    with con:
        con.execute("INSERT INTO t VALUES (1)")
    n = con.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    print(f"n={n}")
    assert n == 1
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

