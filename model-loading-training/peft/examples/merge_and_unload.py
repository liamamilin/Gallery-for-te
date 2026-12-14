"""merge_and_unload。"""
import torch
from peft import LoraConfig, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = get_peft_model(BertModel(cfg), LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"]))
    merged = model.merge_and_unload()
    ids = torch.randint(0, 40, (1, 3))
    out = merged(input_ids=ids)
    assert out.last_hidden_state.shape[-1] == 32
    print("merged")
    print("PASS")

if __name__ == "__main__":
    main()
