"""safe_open 按键读取。"""
import tempfile
from pathlib import Path
import numpy as np
from safetensors import safe_open
from safetensors.numpy import save_file

def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file({"w": np.ones(3, np.float32), "b": np.zeros(1, np.float32)}, path)
        with safe_open(path, framework="np") as f:
            keys = sorted(f.keys())
            w = f.get_tensor("w")
    print(f"keys={keys}")
    assert keys == ["b", "w"] and w.sum() == 3
    print("PASS")

if __name__ == "__main__":
    main()
