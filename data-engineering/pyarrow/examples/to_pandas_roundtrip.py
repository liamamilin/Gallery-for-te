import pyarrow as pa
def main() -> None:
    t = pa.table({"id": [1, 2], "sku": ["A", "B"]})
    df = t.to_pandas(); back = pa.Table.from_pandas(df, preserve_index=False)
    print(back); assert back.column("id").to_pylist() == [1, 2]; print("PASS")
if __name__ == "__main__": main()
