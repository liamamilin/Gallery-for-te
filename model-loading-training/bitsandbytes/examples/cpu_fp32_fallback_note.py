"""CPU Linear 对照回退。"""
import torch
import torch.nn as nn

def main() -> None:
    layer = nn.Linear(16, 8)
    y = layer(torch.randn(2, 16))
    print(y.shape)
    assert y.shape == torch.Size([2, 8])
    print("PASS")

if __name__ == "__main__":
    main()
