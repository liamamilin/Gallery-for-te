"""accelerator.backward。"""
import torch
import torch.nn as nn
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    model = nn.Linear(1, 1)
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    model, opt = acc.prepare(model, opt)
    before = model.weight.detach().clone()
    x = torch.randn(8, 1, device=acc.device)
    y = 2 * x
    loss = nn.MSELoss()(model(x), y)
    opt.zero_grad()
    acc.backward(loss)
    opt.step()
    changed = not torch.allclose(before, model.weight)
    print(f"changed={changed}")
    assert changed
    print("PASS")

if __name__ == "__main__":
    main()
