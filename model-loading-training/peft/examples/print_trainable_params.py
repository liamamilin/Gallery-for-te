"""可训参数统计。"""
from peft import LoraConfig, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=50, hidden_size=32, num_hidden_layers=2, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = get_peft_model(BertModel(cfg), LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"]))
    trainable, total = 0, 0
    for _, p in model.named_parameters():
        n = p.numel()
        total += n
        if p.requires_grad:
            trainable += n
    model.print_trainable_parameters()
    print(f"trainable={trainable} total={total}")
    assert 0 < trainable < total
    print("PASS")

if __name__ == "__main__":
    main()
