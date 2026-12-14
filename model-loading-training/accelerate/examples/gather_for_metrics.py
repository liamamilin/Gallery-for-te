"""gather。"""
import torch
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    t = torch.arange(4, device=acc.device)
    g = acc.gather(t)
    print(g.shape)
    assert g.shape == torch.Size([4])
    print("PASS")

if __name__ == "__main__":
    main()
