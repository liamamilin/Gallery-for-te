"""多张量字典。"""
import tempfile
from pathlib import Path
import torch
from safetensors.torch import load_file, save_file

def main() -> None:
    state = {
        "layer.weight": torch.randn(5, 5),
        "layer.bias": torch.randn(5),
        "head.weight": torch.randn(2, 5),
    }
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file(state, path)
        loaded = load_file(path)
    print(f"keys={len(loaded)}")
    assert set(loaded) == set(state)
    print("PASS")

if __name__ == "__main__":
    main()
