"""batch_size 批编码并 normalize_embeddings=True。"""
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def main() -> None:
    model = SentenceTransformer(MODEL, device="cpu")
    texts = [f"sentence number {i}" for i in range(20)]
    emb = model.encode(texts, batch_size=8, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    norms = np.linalg.norm(emb, axis=1)
    print(f"shape={emb.shape} mean_norm={norms.mean():.4f}")
    assert emb.shape == (20, model.get_sentence_embedding_dimension())
    assert np.allclose(norms, 1.0, atol=1e-4)
    print("PASS")


if __name__ == "__main__":
    main()
