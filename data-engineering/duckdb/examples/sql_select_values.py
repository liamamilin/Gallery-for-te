import duckdb
def main() -> None:
    con = duckdb.connect()
    rows = con.execute("SELECT * FROM (VALUES (1,'A'),(2,'B')) t(id, sku)").fetchall()
    print(rows); assert rows == [(1, "A"), (2, "B")]; print("PASS")
if __name__ == "__main__": main()
