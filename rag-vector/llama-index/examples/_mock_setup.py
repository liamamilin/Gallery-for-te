"""Shared MockEmbedding / MockLLM setup (not a gallery case)."""
from llama_index.core import Settings
from llama_index.core.embeddings import MockEmbedding
from llama_index.core.llms import MockLLM


def apply_mocks(embed_dim: int = 8) -> None:
    Settings.embed_model = MockEmbedding(embed_dim=embed_dim)
    Settings.llm = MockLLM(max_tokens=32)
