"""safetensors torch 往返。"""
import tempfile
from pathlib import Path
import torch
from safetensors.torch import load_file, save_file

def main() -> None:
    w = torch.randn(4, 3)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.safetensors"
        save_file({"weight": w}, path)
        w2 = load_file(path)["weight"]
    equal = torch.equal(w, w2)
    print(f"equal={equal}")
    assert equal
    print("PASS")

if __name__ == "__main__":
    main()
