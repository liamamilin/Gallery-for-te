#!/usr/bin/env python3
"""ollama.chat：多轮 messages，关闭思考（think=False via options/原生 HTTP）。"""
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
        "messages": [
            {"role": "system", "content": "你是简洁助手，只用中文短句回答。"},
            {"role": "user", "content": "用不超过 15 字解释什么是 Ollama。"},
        ],
        "stream": False,
        "think": False,
        "options": {"temperature": 0, "num_predict": 64},
    }
    req = urllib.request.Request(
        f"{HOST}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    msg = data.get("message", {})
    content = (msg.get("content") or "").strip()
    print(f"model={model}")
    print("content:", content)
    assert content, f"空 content；thinking={msg.get('thinking','')[:80]!r}"
    print("OK: /api/chat 返回非空 content")

if __name__ == "__main__":
    main()
