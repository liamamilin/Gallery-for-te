"""target_modules。"""
from peft import LoraConfig, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = get_peft_model(BertModel(cfg), LoraConfig(r=2, lora_alpha=4, target_modules=["query"]))
    names = [n for n, _ in model.named_parameters()]
    has_lora = any("lora_" in n for n in names)
    print(f"has_lora={has_lora}")
    assert has_lora
    print("PASS")

if __name__ == "__main__":
    main()
