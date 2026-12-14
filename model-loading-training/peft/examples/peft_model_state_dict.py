"""peft state_dict。"""
from peft import LoraConfig, get_peft_model
from peft.utils import get_peft_model_state_dict
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = get_peft_model(BertModel(cfg), LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"]))
    sd = get_peft_model_state_dict(model)
    print(f"keys={len(sd)}")
    assert len(sd) > 0 and any("lora" in k for k in sd)
    print("PASS")

if __name__ == "__main__":
    main()
