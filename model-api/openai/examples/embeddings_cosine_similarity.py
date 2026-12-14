#!/usr/bin/env python3
"""Embeddings：两句中文向量余弦相似度。"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, embed_model

TEXTS = ["今天天气很好，适合出门散步。", "外面晴朗温暖，很适合散步。", "数据库事务要保证 ACID。"]

def cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb + 1e-12)

def main() -> None:
    client, mode = make_client(for_embeddings=True)
    model = embed_model()
    print(f"[mode={mode}] model={model}")
    resp = client.embeddings.create(model=model, input=TEXTS)
    vectors = [item.embedding for item in resp.data]
    print("dims:", [len(v) for v in vectors])
    s01 = cosine(vectors[0], vectors[1])
    s02 = cosine(vectors[0], vectors[2])
    print(f"sim(天气句,同义句)={s01:.4f}")
    print(f"sim(天气句,数据库句)={s02:.4f}")
    assert len(vectors[0]) > 8
    if mode != "mock":
        assert s01 > s02, "同义句相似度应高于无关句"
    print("OK: embeddings + 余弦相似度")

if __name__ == "__main__":
    main()
