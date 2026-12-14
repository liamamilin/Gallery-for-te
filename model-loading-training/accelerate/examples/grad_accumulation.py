"""梯度累积。"""
import torch
import torch.nn as nn
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator(gradient_accumulation_steps=2)
    model = nn.Linear(2, 1)
    opt = torch.optim.SGD(model.parameters(), lr=0.05)
    model, opt = acc.prepare(model, opt)
    steps = 0
    for _ in range(2):
        with acc.accumulate(model):
            x = torch.randn(4, 2, device=acc.device)
            loss = nn.MSELoss()(model(x), torch.zeros(4, 1, device=acc.device))
            acc.backward(loss)
            opt.step()
            opt.zero_grad()
            steps += 1
    print(f"steps={steps}")
    assert steps == 2
    print("PASS")

if __name__ == "__main__":
    main()
