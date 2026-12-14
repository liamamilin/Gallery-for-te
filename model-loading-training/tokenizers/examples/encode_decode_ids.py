"""encode/decode。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    tok.train_from_iterator(["hello world"] * 40, BpeTrainer(vocab_size=60, special_tokens=["[UNK]"]))
    ids = tok.encode("hello world").ids
    text = tok.decode(ids)
    print(f"ids={ids} text={text!r}")
    assert "hello" in text and "world" in text
    print("PASS")

if __name__ == "__main__":
    main()
