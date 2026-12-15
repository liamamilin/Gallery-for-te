import pandas as pd
def main() -> None:
    df = pd.DataFrame({"order_id": [10, 11], "sku": ["A", "B"]})
    indexed = df.set_index("order_id"); back = indexed.reset_index(); print(back)
    assert "order_id" in back.columns and indexed.loc[10, "sku"] == "A"; print("PASS")
if __name__ == "__main__": main()
