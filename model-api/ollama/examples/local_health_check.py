#!/usr/bin/env python3
"""检查本机 Ollama 是否可达，并打印模型数量。"""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, list_model_names, HOST

def main() -> None:
    host = require_ollama()
    names = list_model_names()
    print(f"host={host}")
    print(f"models={len(names)}")
    for n in names[:12]:
        print(" -", n)
    assert names, "无本地模型"
    print("OK: Ollama 健康且至少有一个模型")

if __name__ == "__main__":
    main()
