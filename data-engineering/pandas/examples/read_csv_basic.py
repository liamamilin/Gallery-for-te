from pathlib import Path
import pandas as pd
def main() -> None:
    path = Path("_tmp_orders.csv")
    pd.DataFrame({"day": ["2024-01-01", "2024-01-02"], "amount": [10, 20]}).to_csv(path, index=False)
    df = pd.read_csv(path, parse_dates=["day"]); path.unlink(missing_ok=True)
    print(df.dtypes); assert len(df) == 2; assert str(df["day"].dtype).startswith("datetime64"); print("PASS")
if __name__ == "__main__": main()
