"""用 SentenceTransformer 把句子编成稠密向量。"""
from sentence_transformers import SentenceTransformer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    texts = ["A cat sat on the mat.", "一只猫坐在垫子上。"]
    emb = model.encode(texts, convert_to_numpy=True)
    print(f"shape={emb.shape} dtype={emb.dtype}")
    assert emb.shape[0] == 2 and emb.shape[1] > 10
    print("PASS")


if __name__ == "__main__":
    main()
