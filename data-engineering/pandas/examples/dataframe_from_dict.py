import pandas as pd
def main() -> None:
    df = pd.DataFrame([
        {"order_id": 1, "sku": "A", "qty": 2, "price": 10.5},
        {"order_id": 2, "sku": "B", "qty": 1, "price": 20.0},
        {"order_id": 3, "sku": "A", "qty": 5, "price": 9.9},
    ])
    print("shape=", df.shape); print(df.dtypes); print(df)
    assert list(df.columns) == ["order_id", "sku", "qty", "price"]; print("PASS")
if __name__ == "__main__": main()
