"""张量基本运算。"""
import torch

def main() -> None:
    a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
    b = torch.tensor([[1.0, 0.0, 1.0], [0.0, 1.0, 0.0]])
    c = a @ b
    print(c.shape)
    assert c.shape == torch.Size([2, 3])
    assert torch.allclose(c.reshape(-1)[:2], torch.tensor([1.0, 2.0]))
    print("PASS")

if __name__ == "__main__":
    main()
