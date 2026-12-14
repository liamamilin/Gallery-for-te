"""accelerator.device。"""
from accelerate import Accelerator

def main() -> None:
    acc = Accelerator()
    print(f"device={acc.device}")
    assert str(acc.device) in {"cpu", "cuda", "cuda:0", "mps"}
    print("PASS")

if __name__ == "__main__":
    main()
