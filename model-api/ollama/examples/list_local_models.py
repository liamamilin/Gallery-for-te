#!/usr/bin/env python3
"""列出本机已下载模型（ollama.list /api/tags）。"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama
import ollama

def main() -> None:
    require_ollama()
    resp = ollama.list()
    models = getattr(resp, "models", None) or resp.get("models", [])
    print(f"count={len(models)}")
    for m in models:
        name = getattr(m, "model", None) or getattr(m, "name", None) or (m.get("model") if isinstance(m, dict) else m)
        size = getattr(m, "size", None) or (m.get("size") if isinstance(m, dict) else None)
        print(f"{name}\tsize={size}")
    assert models
    print("OK: ollama.list 返回模型列表")

if __name__ == "__main__":
    main()
