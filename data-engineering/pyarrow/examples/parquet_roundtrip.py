from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
def main() -> None:
    path = Path("_tmp_t.parquet"); t = pa.table({"id": [1, 2], "v": [3.5, 4.5]})
    pq.write_table(t, path); back = pq.read_table(path); path.unlink(missing_ok=True)
    print(back); assert back.equals(t); print("PASS")
if __name__ == "__main__": main()
