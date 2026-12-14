"""分类 logits。"""
import torch
from transformers import BertConfig, BertForSequenceClassification

def main() -> None:
    cfg = BertConfig(vocab_size=80, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16, num_labels=3)
    model = BertForSequenceClassification(cfg)
    ids = torch.randint(0, 80, (2, 5))
    logits = model(input_ids=ids).logits
    print(logits.shape)
    assert logits.shape == torch.Size([2, 3])
    print("PASS")

if __name__ == "__main__":
    main()
