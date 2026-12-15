import duckdb
def main() -> None:
    con = duckdb.connect()
    con.execute("CREATE TABLE orders AS SELECT * FROM (VALUES ('A',2),('B',1),('A',5)) t(sku, qty)")
    rows = dict(con.execute("SELECT sku, SUM(qty) FROM orders GROUP BY 1").fetchall())
    print(rows); assert rows["A"] == 7; print("PASS")
if __name__ == "__main__": main()
