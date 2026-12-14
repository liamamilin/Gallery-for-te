"""save/from_pretrained 本地。"""
import tempfile
import torch
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=50, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    m = BertModel(cfg)
    with tempfile.TemporaryDirectory() as td:
        m.save_pretrained(td)
        m2 = BertModel.from_pretrained(td)
    equal = torch.equal(m.embeddings.word_embeddings.weight, m2.embeddings.word_embeddings.weight)
    print(f"equal={equal}")
    assert equal
    print("PASS")

if __name__ == "__main__":
    main()
