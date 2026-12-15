import pandas as pd
def main() -> None:
    df = pd.DataFrame([{"order_id": 1, "sku": "A", "qty": 2}, {"order_id": 2, "sku": "B", "qty": 1}, {"order_id": 3, "sku": "A", "qty": 5}])
    out = df.query("qty >= 2 and sku == 'A'"); print(out); assert set(out["order_id"]) == {1, 3}; print("PASS")
if __name__ == "__main__": main()
