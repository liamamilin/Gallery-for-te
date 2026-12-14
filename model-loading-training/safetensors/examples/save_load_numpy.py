"""safetensors numpy 往返。"""
import tempfile
from pathlib import Path
import numpy as np
from safetensors.numpy import load_file, save_file

def main() -> None:
    arr = np.arange(6, dtype=np.float32).reshape(2, 3)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "a.safetensors"
        save_file({"weight": arr}, path)
        loaded = load_file(path)["weight"]
    equal = np.array_equal(arr, loaded)
    print(f"equal={equal}")
    assert equal
    print("PASS")

if __name__ == "__main__":
    main()
