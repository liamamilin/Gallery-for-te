"""批 padding 张量。"""
import tempfile
from pathlib import Path
from transformers import BertTokenizerFast

def main() -> None:
    vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "a", "b", "c", "d"]
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "vocab.txt"
        path.write_text("\n".join(vocab) + "\n", encoding="utf-8")
        tok = BertTokenizerFast(vocab_file=str(path))
        batch = tok(["a b", "a b c d"], padding=True, return_tensors="pt")
    print(f"shape={list(batch['input_ids'].shape)}")
    assert batch["input_ids"].shape[0] == 2
    assert batch["input_ids"].shape == batch["attention_mask"].shape
    print("PASS")

if __name__ == "__main__":
    main()
