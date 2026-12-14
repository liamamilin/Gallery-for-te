"""save_state / load_state。"""
import tempfile
from pathlib import Path
import torch
import torch.nn as nn
from accelerate import Accelerator

def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        acc = Accelerator(project_dir=td)
        model = nn.Linear(2, 1)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)
        model, opt = acc.prepare(model, opt)
        ckpt = Path(td) / "ckpt"
        acc.save_state(str(ckpt))
        acc.load_state(str(ckpt))
    print("loaded")
    print("PASS")

if __name__ == "__main__":
    main()
