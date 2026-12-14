"""dtype 往返。"""
import tempfile
from pathlib import Path
import numpy as np
from safetensors.numpy import load_file, save_file

def main() -> None:
    tensors = {
        "f16": np.ones(2, dtype=np.float16),
        "i64": np.arange(3, dtype=np.int64),
    }
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file(tensors, path)
        loaded = load_file(path)
    assert loaded["f16"].dtype == np.float16
    assert loaded["i64"].dtype == np.int64
    print("dtypes ok")
    print("PASS")

if __name__ == "__main__":
    main()
