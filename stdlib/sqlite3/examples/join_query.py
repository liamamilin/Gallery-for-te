"""JOIN 查询。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.executescript(
        """
        CREATE TABLE users(id INT, name TEXT);
        CREATE TABLE orders(uid INT, amount INT);
        INSERT INTO users VALUES (1, 'alice');
        INSERT INTO orders VALUES (1, 10);
        """
    )
    rows = con.execute(
        "SELECT u.name, o.amount FROM users u JOIN orders o ON u.id=o.uid"
    ).fetchall()
    print(rows)
    assert rows == [("alice", 10)]
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

