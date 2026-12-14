"""CPU 小训练循环。"""
import torch
import torch.nn as nn

def main() -> None:
    torch.manual_seed(0)
    model = nn.Linear(1, 1)
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    loss_fn = nn.MSELoss()
    x = torch.linspace(-1, 1, 32).unsqueeze(1)
    y = 2 * x
    losses = []
    for _ in range(40):
        pred = model(x)
        loss = loss_fn(pred, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    print(f"loss_start={losses[0]:.4f} loss_end={losses[-1]:.4f}")
    assert losses[-1] < losses[0] * 0.2
    print("PASS")

if __name__ == "__main__":
    main()
