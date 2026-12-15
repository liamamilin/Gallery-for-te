import duckdb
def main() -> None:
    con = duckdb.connect()
    rows = con.execute("""
      SELECT day, SUM(qty) OVER (ORDER BY day) AS running
      FROM (VALUES (DATE '2024-01-01',1),(DATE '2024-01-02',2),(DATE '2024-01-03',3)) t(day, qty)
      ORDER BY 1
    """).fetchall()
    print(rows); assert rows[-1][1] == 6; print("PASS")
if __name__ == "__main__": main()
