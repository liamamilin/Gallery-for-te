import duckdb
def main() -> None:
    con = duckdb.connect()
    con.execute("CREATE TABLE src AS SELECT * FROM (VALUES (1),(2),(3)) v(id)")
    con.execute("CREATE TABLE even AS SELECT * FROM src WHERE id % 2 = 0")
    n = con.execute("SELECT COUNT(*) FROM even").fetchone()[0]
    print(n); assert n == 1; print("PASS")
if __name__ == "__main__": main()
