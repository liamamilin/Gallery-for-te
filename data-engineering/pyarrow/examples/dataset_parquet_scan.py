from pathlib import Path
import shutil
import pyarrow as pa
import pyarrow.parquet as pq
import pyarrow.dataset as ds
def main() -> None:
    root = Path("_tmp_ds"); 
    if root.exists(): shutil.rmtree(root)
    root.mkdir()
    pq.write_table(pa.table({"id": [1, 2]}), root / "a.parquet")
    pq.write_table(pa.table({"id": [3]}), root / "b.parquet")
    table = ds.dataset(str(root), format="parquet").to_table()
    shutil.rmtree(root)
    print(table); assert table.num_rows == 3; print("PASS")
if __name__ == "__main__": main()
