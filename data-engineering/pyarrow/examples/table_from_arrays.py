import pyarrow as pa
def main() -> None:
    t = pa.table({"id": [1, 2, 3], "sku": ["A", "B", "A"], "qty": [2, 1, 5]})
    print(t); print(t.schema); assert t.num_rows == 3; print("PASS")
if __name__ == "__main__": main()
