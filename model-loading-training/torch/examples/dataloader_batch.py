"""DataLoader 批迭代。"""
import torch
from torch.utils.data import DataLoader, TensorDataset

def main() -> None:
    x = torch.arange(10).float().unsqueeze(1)
    y = x * 2
    loader = DataLoader(TensorDataset(x, y), batch_size=4)
    batches = list(loader)
    print(f"batches={len(batches)} last={batches[-1][0].shape}")
    assert len(batches) == 3 and batches[-1][0].shape[0] == 2
    print("PASS")

if __name__ == "__main__":
    main()
