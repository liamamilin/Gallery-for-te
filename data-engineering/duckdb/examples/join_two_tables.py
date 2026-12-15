import duckdb
def main() -> None:
    con = duckdb.connect()
    con.execute("CREATE TABLE o AS SELECT * FROM (VALUES (1,'A')) t(id, sku)")
    con.execute("CREATE TABLE d AS SELECT * FROM (VALUES ('A','food')) t(sku, category)")
    cat = con.execute("SELECT d.category FROM o JOIN d USING (sku)").fetchone()[0]
    print(cat); assert cat == "food"; print("PASS")
if __name__ == "__main__": main()
