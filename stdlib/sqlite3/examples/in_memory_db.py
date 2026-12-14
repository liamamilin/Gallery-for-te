"""内存数据库。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t(x INT)")
    con.execute("INSERT INTO t VALUES (7)")
    assert con.execute("SELECT x FROM t").fetchone()[0] == 7
    print("ok")
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

