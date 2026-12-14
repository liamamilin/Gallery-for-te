"""多语言模型：中英近义句相似度应高于无关句。"""
from sentence_transformers import SentenceTransformer, util

MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    zh = model.encode("今天天气很好", convert_to_tensor=True)
    en = model.encode("The weather is nice today", convert_to_tensor=True)
    other = model.encode("Database indexing strategies", convert_to_tensor=True)
    s1 = float(util.cos_sim(zh, en))
    s2 = float(util.cos_sim(zh, other))
    print(f"zh-en={s1:.4f} zh-other={s2:.4f}")
    assert s1 > s2
    print("PASS")


if __name__ == "__main__":
    main()
