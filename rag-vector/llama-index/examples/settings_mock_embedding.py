"""显式配置 Settings.embed_model = MockEmbedding 并编码一句话。"""
from llama_index.core import Settings
from llama_index.core.embeddings import MockEmbedding


def main() -> None:
    emb = MockEmbedding(embed_dim=16)
    Settings.embed_model = emb
    vec = emb.get_text_embedding("hello gallery")
    print(f"dim={len(vec)} head={vec[:4]}")
    assert len(vec) == 16
    print("PASS")


if __name__ == "__main__":
    main()
