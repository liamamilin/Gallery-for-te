import pandas as pd
def main() -> None:
    df = pd.DataFrame({"ts": pd.to_datetime(["2024-01-01 10:00", "2024-01-01 18:00", "2024-01-02 09:00"]), "amount": [10, 20, 20]}).set_index("ts")
    daily = df["amount"].resample("D").sum(); print(daily)
    assert int(daily.loc["2024-01-01"]) == 30; print("PASS")
if __name__ == "__main__": main()
