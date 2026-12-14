"""本地句向量（mean pool）。"""
import torch
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=60, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = BertModel(cfg).eval()
    ids = torch.randint(0, 60, (1, 6))
    mask = torch.ones_like(ids)
    with torch.no_grad():
        h = model(input_ids=ids, attention_mask=mask).last_hidden_state
        emb = (h * mask.unsqueeze(-1)).sum(1) / mask.sum(1, keepdim=True)
    print(f"dim={emb.shape[-1]}")
    assert emb.shape == torch.Size([1, 32])
    print("PASS")

if __name__ == "__main__":
    main()
