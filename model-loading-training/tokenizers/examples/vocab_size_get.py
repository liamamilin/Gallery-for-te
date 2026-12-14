"""词表大小。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    tok.train_from_iterator(["hello world tokens"] * 40, BpeTrainer(vocab_size=70, special_tokens=["[UNK]"]))
    n = tok.get_vocab_size()
    print(f"vocab_size={n}")
    assert n > 1
    print("PASS")

if __name__ == "__main__":
    main()
