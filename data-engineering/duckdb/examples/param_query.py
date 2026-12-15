import duckdb
def main() -> None:
    con = duckdb.connect()
    con.execute("CREATE TABLE t AS SELECT * FROM (VALUES (1,'A'),(2,'B')) v(id, sku)")
    row = con.execute("SELECT * FROM t WHERE sku = ?", ["A"]).fetchone()
    print(row); assert row == (1, "A"); print("PASS")
if __name__ == "__main__": main()
