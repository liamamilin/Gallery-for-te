"""encode_batch。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    tok.train_from_iterator(["one two three four"] * 40, BpeTrainer(vocab_size=80, special_tokens=["[UNK]"]))
    batch = tok.encode_batch(["one two", "three", "four one"])
    print(f"n={len(batch)}")
    assert len(batch) == 3 and all(len(x.ids) > 0 for x in batch)
    print("PASS")

if __name__ == "__main__":
    main()
