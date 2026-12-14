"""no_grad 推理。"""
import torch
import torch.nn as nn

def main() -> None:
    m = nn.Linear(3, 1)
    x = torch.randn(2, 3)
    with torch.no_grad():
        y = m(x)
    print(f"requires_grad={y.requires_grad}")
    assert y.requires_grad is False
    print("PASS")

if __name__ == "__main__":
    main()
