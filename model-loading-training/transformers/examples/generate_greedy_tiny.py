"""小 GPT2 generate。"""
import torch
from transformers import GPT2Config, GPT2LMHeadModel

def main() -> None:
    cfg = GPT2Config(vocab_size=100, n_embd=64, n_layer=2, n_head=4, n_positions=64)
    model = GPT2LMHeadModel(cfg)
    model.eval()
    ids = torch.randint(0, 100, (1, 3))
    with torch.no_grad():
        out = model.generate(ids, max_new_tokens=5, do_sample=False)
    print(f"in={ids.shape[1]} out={out.shape[1]}")
    assert out.shape[1] == ids.shape[1] + 5
    print("PASS")

if __name__ == "__main__":
    main()
