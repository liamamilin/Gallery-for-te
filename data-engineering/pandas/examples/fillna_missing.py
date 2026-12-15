import pandas as pd
def main() -> None:
    df = pd.DataFrame({"name": ["Ada", None, "Lin"], "score": [90.0, None, 80.0]})
    df["score"] = df["score"].fillna(df["score"].median())
    cleaned = df.dropna(subset=["name"]); print(cleaned)
    assert cleaned["score"].isna().sum() == 0 and len(cleaned) == 2; print("PASS")
if __name__ == "__main__": main()
