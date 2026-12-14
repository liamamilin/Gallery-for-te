"""autograd backward。"""
import torch

def main() -> None:
    x = torch.tensor([1.0, 2.0], requires_grad=True)
    y = (x ** 2).sum()
    y.backward()
    print(f"grad={x.grad}")
    assert torch.allclose(x.grad, torch.tensor([2.0, 4.0]))
    print("PASS")

if __name__ == "__main__":
    main()
