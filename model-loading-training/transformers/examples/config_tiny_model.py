"""Config 构造小 Bert。"""
import torch
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(
        vocab_size=100,
        hidden_size=32,
        num_hidden_layers=2,
        num_attention_heads=4,
        intermediate_size=64,
        max_position_embeddings=32,
    )
    model = BertModel(cfg)
    model.eval()
    ids = torch.randint(0, 100, (1, 4))
    with torch.no_grad():
        out = model(input_ids=ids)
    print(f"shape={list(out.last_hidden_state.shape)}")
    assert out.last_hidden_state.shape == torch.Size([1, 4, 32])
    print("PASS")

if __name__ == "__main__":
    main()
