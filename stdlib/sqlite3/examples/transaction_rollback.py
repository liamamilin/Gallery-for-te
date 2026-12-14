"""事务 rollback / commit。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE t(x INT)")
    con.execute("INSERT INTO t VALUES (1)")
    con.rollback()
    n0 = con.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    con.execute("INSERT INTO t VALUES (1)")
    con.commit()
    n1 = con.execute("SELECT COUNT(*) FROM t").fetchone()[0]
    print(f"after_rollback={n0} after_commit={n1}")
    assert n0 == 0 and n1 == 1
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

