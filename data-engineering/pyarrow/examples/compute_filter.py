import pyarrow as pa
import pyarrow.compute as pc
def main() -> None:
    t = pa.table({"sku": ["A", "B", "A"], "qty": [2, 1, 5]})
    out = t.filter(pc.greater_equal(t["qty"], 2)); print(out)
    assert out.num_rows == 2; print("PASS")
if __name__ == "__main__": main()
