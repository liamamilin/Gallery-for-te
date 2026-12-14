"""参数化查询。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE users(name TEXT)")
    con.executemany("INSERT INTO users VALUES (?)", [("alice",), ("bob",)])
    row = con.execute("SELECT name FROM users WHERE name = ?", ("bob",)).fetchone()
    print(row)
    assert row == ("bob",)
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

