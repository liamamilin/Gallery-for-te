"""nn.Module 前向。"""
import torch
import torch.nn as nn

class TinyMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 2))

    def forward(self, x):
        return self.net(x)

def main() -> None:
    m = TinyMLP()
    y = m(torch.randn(4, 8))
    print(y.shape)
    assert y.shape == torch.Size([4, 2])
    print("PASS")

if __name__ == "__main__":
    main()
