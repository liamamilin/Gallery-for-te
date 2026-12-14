"""用 CrossEncoder 对检索候选重打分排序。"""
from sentence_transformers import CrossEncoder

MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def main() -> None:
    model = CrossEncoder(MODEL, device="cpu")
    query = "how to make pasta"
    cands = [
        "A guide to boiling spaghetti",
        "Stock market analysis today",
        "Italian pasta recipes for beginners",
    ]
    pairs = [[query, c] for c in cands]
    scores = model.predict(pairs)
    ranked = sorted(zip(cands, scores), key=lambda x: float(x[1]), reverse=True)
    for c, s in ranked:
        print(f"{float(s):.4f}  {c}")
    assert "pasta" in ranked[0][0].lower() or "spaghetti" in ranked[0][0].lower()
    print("PASS")


if __name__ == "__main__":
    main()
