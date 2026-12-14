"""loss + optimizer 单步。"""
import torch
import torch.nn as nn

def main() -> None:
    torch.manual_seed(0)
    m = nn.Linear(4, 3)
    before = m.weight.detach().clone()
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    loss = nn.CrossEntropyLoss()(m(torch.randn(8, 4)), torch.randint(0, 3, (8,)))
    opt.zero_grad()
    loss.backward()
    opt.step()
    changed = not torch.allclose(before, m.weight)
    print(f"changed={changed}")
    assert changed
    print("PASS")

if __name__ == "__main__":
    main()
