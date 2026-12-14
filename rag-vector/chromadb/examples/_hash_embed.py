"""Deterministic local embedding for demos (not a gallery case)."""
from typing import List
import hashlib
import math


class HashEmbeddingFunction:
    def __init__(self, dim: int = 32):
        self.dim = dim

    def name(self) -> str:
        return "hash-demo"

    def __call__(self, input: List[str]) -> List[List[float]]:
        out = []
        for text in input:
            vec = []
            for i in range(self.dim):
                h = hashlib.sha256(f"{i}:{text}".encode()).digest()
                vec.append((h[0] / 255.0) * 2 - 1)
            # L2 normalize
            n = math.sqrt(sum(v * v for v in vec)) or 1.0
            out.append([v / n for v in vec])
        return out
