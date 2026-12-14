"""加载适配器。"""
import tempfile
import torch
from peft import LoraConfig, PeftModel, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    with tempfile.TemporaryDirectory() as td:
        base = BertModel(cfg)
        model = get_peft_model(base, LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"]))
        model.save_pretrained(td)
        loaded = PeftModel.from_pretrained(BertModel(cfg), td)
        ids = torch.randint(0, 40, (1, 3))
        out = loaded(input_ids=ids)
        assert out.last_hidden_state.shape[0] == 1
    print("loaded ok")
    print("PASS")

if __name__ == "__main__":
    main()
