"""LoRA 附着。"""
import torch
from peft import LoraConfig, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=60, hidden_size=32, num_hidden_layers=2, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    base = BertModel(cfg)
    peft_cfg = LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"], bias="none")
    model = get_peft_model(base, peft_cfg)
    ids = torch.randint(0, 60, (1, 4))
    out = model(input_ids=ids)
    assert out.last_hidden_state.shape[-1] == 32
    print("ok forward")
    print("PASS")

if __name__ == "__main__":
    main()
