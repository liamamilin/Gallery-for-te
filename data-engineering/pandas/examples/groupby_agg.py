import pandas as pd
def main() -> None:
    df = pd.DataFrame([{"sku": "A", "qty": 2, "price": 10.0}, {"sku": "B", "qty": 1, "price": 20.0}, {"sku": "A", "qty": 5, "price": 10.4}])
    out = df.groupby("sku", as_index=False).agg(qty=("qty", "sum"), price=("price", "mean")); print(out)
    assert int(out.set_index("sku").loc["A", "qty"]) == 7; print("PASS")
if __name__ == "__main__": main()
