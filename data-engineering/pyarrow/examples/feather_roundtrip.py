from pathlib import Path
import pyarrow as pa
import pyarrow.feather as feather
def main() -> None:
    path = Path("_tmp_t.feather"); t = pa.table({"name": ["a", "b"], "n": [1, 2]})
    feather.write_feather(t, path); back = feather.read_table(path); path.unlink(missing_ok=True)
    assert back.num_rows == 2 and back.column("n").to_pylist() == [1, 2]; print("PASS")
if __name__ == "__main__": main()
