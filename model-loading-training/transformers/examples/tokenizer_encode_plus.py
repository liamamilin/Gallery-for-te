"""本地 vocab 的 BertTokenizerFast。"""
import tempfile
from pathlib import Path
from transformers import BertTokenizerFast

def main() -> None:
    vocab = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "hello", "world", "token"]
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "vocab.txt"
        path.write_text("\n".join(vocab) + "\n", encoding="utf-8")
        tok = BertTokenizerFast(vocab_file=str(path), do_lower_case=True)
        enc = tok("hello world")
    print(enc["input_ids"])
    assert len(enc["input_ids"]) > 0
    print("PASS")

if __name__ == "__main__":
    main()
