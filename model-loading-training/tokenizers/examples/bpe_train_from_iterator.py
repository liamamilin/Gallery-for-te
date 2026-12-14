"""训练 BPE。"""
from tokenizers import Tokenizer
from tokenizers.models import BPE
from tokenizers.trainers import BpeTrainer
from tokenizers.pre_tokenizers import Whitespace

def main() -> None:
    tok = Tokenizer(BPE(unk_token="[UNK]"))
    tok.pre_tokenizer = Whitespace()
    trainer = BpeTrainer(vocab_size=100, special_tokens=["[UNK]", "[CLS]", "[SEP]", "[PAD]", "[MASK]"])
    corpus = [f"hello world {i} machine learning tokens" for i in range(50)]
    tok.train_from_iterator(corpus, trainer=trainer)
    ids = tok.encode("hello world").ids
    print(f"ids={ids}")
    assert len(ids) > 0
    print("PASS")

if __name__ == "__main__":
    main()
