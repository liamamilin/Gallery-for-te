"""metadata 头。"""
import tempfile
from pathlib import Path
import numpy as np
from safetensors import safe_open
from safetensors.numpy import save_file

def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file({"x": np.zeros(2, dtype=np.float32)}, path, metadata={"format": "pt"})
        with safe_open(path, framework="np") as f:
            meta = f.metadata()
    print(f"format={meta.get('format')}")
    assert meta["format"] == "pt"
    print("PASS")

if __name__ == "__main__":
    main()
