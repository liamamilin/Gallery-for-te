"""在小语料上做语义检索 top-k。"""
from sentence_transformers import SentenceTransformer, util

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CORPUS = [
    "How to bake a chocolate cake",
    "Tips for training a puppy",
    "Introduction to vector databases",
    "Chocolate frosting recipe",
    "Milvus and Qdrant comparison",
]


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    corpus_emb = model.encode(CORPUS, convert_to_tensor=True, normalize_embeddings=True)
    query = "cake baking dessert"
    q = model.encode(query, convert_to_tensor=True, normalize_embeddings=True)
    hits = util.semantic_search(q, corpus_emb, top_k=2)[0]
    for h in hits:
        print(f"{h['score']:.4f}  {CORPUS[h['corpus_id']]}")
    top_texts = [CORPUS[h["corpus_id"]] for h in hits]
    assert any("cake" in t.lower() or "Chocolate" in t or "chocolate" in t for t in top_texts)
    print("PASS")


if __name__ == "__main__":
    main()
