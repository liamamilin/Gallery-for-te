#!/usr/bin/env python3
"""流式 chat：逐行 NDJSON，拼接 message.content。"""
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
        "messages": [{"role": "user", "content": "用中文写一句关于本地大模型的短句，不超过 20 字。"}],
        "stream": True,
        "think": False,
        "options": {"temperature": 0, "num_predict": 64},
    }
    req = urllib.request.Request(
        f"{HOST}/api/chat",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    parts: list[str] = []
    print("stream:", end=" ", flush=True)
    with urllib.request.urlopen(req, timeout=180) as resp:
        for line in resp:
            if not line.strip():
                continue
            ev = json.loads(line.decode())
            piece = (ev.get("message") or {}).get("content") or ""
            if piece:
                print(piece, end="", flush=True)
                parts.append(piece)
            if ev.get("done"):
                break
    print()
    gathered = "".join(parts).strip()
    print("gathered:", gathered)
    assert gathered
    print("OK: 流式 chat 汇总非空")

if __name__ == "__main__":
    main()
