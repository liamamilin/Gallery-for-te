import duckdb
import pandas as pd
def main() -> None:
    df = pd.DataFrame({"price": [10.0, 20.0]})
    con = duckdb.connect(); con.register("prices", df)
    avg = con.execute("SELECT AVG(price) FROM prices").fetchone()[0]
    print(avg); assert float(avg) == 15.0; print("PASS")
if __name__ == "__main__": main()
