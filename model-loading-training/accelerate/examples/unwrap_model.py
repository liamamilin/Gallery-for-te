"""unwrap_model。"""
import torch.nn as nn
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    model = acc.prepare(nn.Linear(3, 1))
    raw = acc.unwrap_model(model)
    print(type(raw).__name__)
    assert isinstance(raw, nn.Linear)
    print("PASS")

if __name__ == "__main__":
    main()
