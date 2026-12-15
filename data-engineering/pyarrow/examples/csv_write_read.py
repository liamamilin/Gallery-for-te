from pathlib import Path
import pyarrow as pa
import pyarrow.csv as pacsv
def main() -> None:
    path = Path("_tmp_a.csv"); t = pa.table({"id": [1, 2], "sku": ["A", "B"]})
    pacsv.write_csv(t, path); back = pacsv.read_csv(path); path.unlink(missing_ok=True)
    print(back); assert back.num_rows == 2; print("PASS")
if __name__ == "__main__": main()
