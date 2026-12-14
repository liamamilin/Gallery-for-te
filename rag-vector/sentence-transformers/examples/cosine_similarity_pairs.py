"""对句向量算余弦相似度，验证近义句高于无关句。"""
from sentence_transformers import SentenceTransformer, util

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    a = model.encode("I like apples", convert_to_tensor=True)
    b = model.encode("Apples are my favorite fruit", convert_to_tensor=True)
    c = model.encode("The stock market crashed", convert_to_tensor=True)
    sim_ab = float(util.cos_sim(a, b))
    sim_ac = float(util.cos_sim(a, c))
    print(f"sim(apple,apple-ish)={sim_ab:.4f} sim(apple,market)={sim_ac:.4f}")
    assert sim_ab > sim_ac
    print("PASS")


if __name__ == "__main__":
    main()
