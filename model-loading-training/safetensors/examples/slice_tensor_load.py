"""get_slice 切片读取。"""
import tempfile
from pathlib import Path
import numpy as np
from safetensors import safe_open
from safetensors.numpy import save_file

def main() -> None:
    arr = np.arange(12, dtype=np.float32).reshape(3, 4)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file({"w": arr}, path)
        with safe_open(path, framework="np") as f:
            row0 = f.get_slice("w")[0, :]
    assert np.array_equal(row0, arr[0])
    print("row0 ok")
    print("PASS")

if __name__ == "__main__":
    main()
