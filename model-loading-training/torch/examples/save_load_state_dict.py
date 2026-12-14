"""save/load state_dict。"""
import tempfile
from pathlib import Path
import torch
import torch.nn as nn

def main() -> None:
    m = nn.Linear(3, 2)
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "m.pt"
        torch.save(m.state_dict(), path)
        m2 = nn.Linear(3, 2)
        m2.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    equal = torch.allclose(m.weight, m2.weight) and torch.allclose(m.bias, m2.bias)
    print(f"equal={equal}")
    assert equal
    print("PASS")

if __name__ == "__main__":
    main()
