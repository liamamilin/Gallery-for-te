"""截断与填充。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    special = ["[UNK]", "[PAD]"]
    tok.train_from_iterator(["a b c d e f"] * 40, BpeTrainer(vocab_size=80, special_tokens=special))
    tok.enable_padding(length=4, pad_token="[PAD]")
    tok.enable_truncation(max_length=4)
    batch = tok.encode_batch(["a", "a b c d e"])
    lens = [len(x.ids) for x in batch]
    print(f"lens={lens}")
    assert lens == [4, 4]
    print("PASS")

if __name__ == "__main__":
    main()
