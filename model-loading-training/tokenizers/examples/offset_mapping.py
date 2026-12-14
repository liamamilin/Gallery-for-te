"""offsets 对齐。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    tok.train_from_iterator(["hello world"] * 30, BpeTrainer(vocab_size=60, special_tokens=["[UNK]"]))
    text = "hello world"
    enc = tok.encode(text)
    assert enc.offsets
    for start, end in enc.offsets:
        assert 0 <= start <= end <= len(text)
    print("offsets ok")
    print("PASS")

if __name__ == "__main__":
    main()
