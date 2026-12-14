#!/usr/bin/env python3
"""ollama generate：单提示补全。"""
from __future__ import annotations
import json, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, pick_chat_model, HOST

def main() -> None:
    require_ollama()
    model = pick_chat_model()
    payload = {
        "model": model,
        "prompt": "把「机器学习」四个字翻译成英文，只输出英文单词或词组：",
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_predict": 32},
    }
    req = urllib.request.Request(
        f"{HOST}/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    text = (data.get("response") or "").strip()
    print(f"model={model}")
    print("response:", text)
    assert text
    print("OK: /api/generate 返回非空 response")

if __name__ == "__main__":
    main()
