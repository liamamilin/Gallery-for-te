import pyarrow as pa
def main() -> None:
    t = pa.table({"qty": [1, 2, 3]})
    out = t.cast(pa.schema([("qty", pa.float64())]))
    print(out.schema); assert pa.types.is_float64(out.schema.field("qty").type); print("PASS")
if __name__ == "__main__": main()
