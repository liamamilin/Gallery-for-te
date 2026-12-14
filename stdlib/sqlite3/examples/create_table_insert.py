"""建表插入。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE users(name TEXT, active INT)")
    con.execute("INSERT INTO users VALUES ('alice', 1)")
    con.commit()
    row = con.execute("SELECT name, active FROM users").fetchone()
    print(row)
    assert row == ("alice", 1)
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

