#!/usr/bin/env python3
"""/api/embed：文本向量。"""
from __future__ import annotations
import json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, pick_embed_model, HOST

def main() -> None:
    require_ollama()
    model = pick_embed_model()
    payload = {"model": model, "input": ["本地模型很好用", "数据库事务"]}
    req = urllib.request.Request(
        f"{HOST}/api/embed",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    embs = data.get("embeddings") or []
    print(f"model={model}")
    print("count=", len(embs), "dims=", [len(v) for v in embs])
    assert len(embs) == 2 and len(embs[0]) > 8
    print("OK: /api/embed 返回向量")

if __name__ == "__main__":
    main()
