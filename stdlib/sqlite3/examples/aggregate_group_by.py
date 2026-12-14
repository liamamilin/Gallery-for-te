"""GROUP BY 聚合。"""
import sqlite3

def main() -> None:
    con = sqlite3.connect(":memory:")
    con.executescript(
        """
        CREATE TABLE sales(cat TEXT, amount INT);
        INSERT INTO sales VALUES ('a', 10), ('a', 20), ('b', 5);
        """
    )
    rows = con.execute(
        "SELECT cat, SUM(amount) FROM sales GROUP BY cat ORDER BY cat"
    ).fetchall()
    print(rows)
    assert rows == [("a", 30), ("b", 5)]
    con.close()
    print("PASS")

if __name__ == "__main__":
    main()

