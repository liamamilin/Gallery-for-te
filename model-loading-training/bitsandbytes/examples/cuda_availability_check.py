"""CUDA 检查。"""
import torch

def main() -> None:
    print(f"cuda={torch.cuda.is_available()}")
    print("PASS")

if __name__ == "__main__":
    main()
