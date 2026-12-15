import pandas as pd
def main() -> None:
    orders = pd.DataFrame({"order_id": [1, 2, 3], "sku": ["A", "B", "C"]})
    dim = pd.DataFrame({"sku": ["A", "B"], "category": ["food", "tool"]})
    out = orders.merge(dim, on="sku", how="left"); print(out)
    assert out.loc[out["sku"] == "C", "category"].isna().all(); print("PASS")
if __name__ == "__main__": main()
