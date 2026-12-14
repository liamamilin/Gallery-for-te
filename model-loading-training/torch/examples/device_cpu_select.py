"""device 选择。"""
import torch

def main() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    x = torch.ones(2, device=device)
    print(f"device={device}")
    assert x.device.type == device.type
    print("PASS")

if __name__ == "__main__":
    main()
