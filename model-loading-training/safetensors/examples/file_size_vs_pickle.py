"""safetensors 与 torch.save 都可往返。"""
import tempfile
from pathlib import Path
import torch
from safetensors.torch import load_file, save_file

def main() -> None:
    w = torch.randn(32, 32)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        st = td / "a.safetensors"
        pt = td / "a.pt"
        save_file({"w": w}, st)
        torch.save({"w": w}, pt)
        w1 = load_file(st)["w"]
        w2 = torch.load(pt, map_location="cpu", weights_only=True)["w"]
    assert torch.equal(w, w1) and torch.equal(w, w2)
    print("both ok")
    print("PASS")

if __name__ == "__main__":
    main()
