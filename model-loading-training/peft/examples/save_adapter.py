"""保存适配器。"""
import tempfile
from pathlib import Path
from peft import LoraConfig, get_peft_model
from transformers import BertConfig, BertModel

def main() -> None:
    cfg = BertConfig(vocab_size=40, hidden_size=32, num_hidden_layers=1, num_attention_heads=4,
                     intermediate_size=64, max_position_embeddings=16)
    model = get_peft_model(BertModel(cfg), LoraConfig(r=2, lora_alpha=4, target_modules=["query", "value"]))
    with tempfile.TemporaryDirectory() as td:
        model.save_pretrained(td)
        files = list(Path(td).iterdir())
        print([p.name for p in files])
        assert any("adapter_config" in p.name for p in files)
    print("saved")
    print("PASS")

if __name__ == "__main__":
    main()
