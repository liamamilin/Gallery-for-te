"""sqlite3.Row 列名访问。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.row_factory = sqlite3.Row
    con.execute("CREATE TABLE users(name TEXT)")
    con.execute("INSERT INTO users VALUES ('alice')")
    row = con.execute("SELECT name FROM users").fetchone()
    print(row["name"])
    assert row["name"] == "alice"
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

