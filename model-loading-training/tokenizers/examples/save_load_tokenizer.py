"""保存加载 tokenizer。"""
import tempfile
from pathlib import Path
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def build():
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    trainer = BpeTrainer(vocab_size=80, special_tokens=["[UNK]", "[PAD]"])
    tok.train_from_iterator(["alpha beta gamma"] * 30, trainer)
    return tok

def main() -> None:
    tok = build()
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "tok.json"
        tok.save(str(path))
        tok2 = Tokenizer.from_file(str(path))
    a = tok.encode("alpha beta").ids
    b = tok2.encode("alpha beta").ids
    print(f"equal={a == b}")
    assert a == b
    print("PASS")

if __name__ == "__main__":
    main()
