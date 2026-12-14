"""特殊符号 id。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    tok.train_from_iterator(["hello"] * 20, BpeTrainer(vocab_size=50, special_tokens=["[UNK]", "[PAD]"]))
    pid = tok.token_to_id("[PAD]")
    assert pid is not None
    assert tok.id_to_token(pid) == "[PAD]"
    print(f"pad={tok.id_to_token(pid)}")
    print("PASS")

if __name__ == "__main__":
    main()
