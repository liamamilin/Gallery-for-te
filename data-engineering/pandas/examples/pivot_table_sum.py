import pandas as pd
def main() -> None:
    df = pd.DataFrame({"region": ["East", "East", "West"], "category": ["food", "tool", "food"], "amount": [30, 20, 15]})
    mat = df.pivot_table(index="region", columns="category", values="amount", aggfunc="sum", fill_value=0); print(mat)
    assert mat.loc["East", "food"] == 30; print("PASS")
if __name__ == "__main__": main()
