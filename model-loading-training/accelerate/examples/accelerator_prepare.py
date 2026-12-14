"""Accelerator.prepare。"""
import torch
import torch.nn as nn
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    model = nn.Linear(8, 2)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    model, opt = acc.prepare(model, opt)
    y = model(torch.randn(4, 8, device=acc.device))
    print(y.shape)
    assert y.shape == torch.Size([4, 2])
    print("PASS")

if __name__ == "__main__":
    main()
