#!/usr/bin/env python3
"""经 OpenAI 兼容端点 /v1/chat/completions 访问 Ollama。"""
from __future__ import annotations
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_ollama, pick_chat_model, HOST
from openai import OpenAI

def main() -> None:
    require_ollama()
    model = pick_chat_model()
    client = OpenAI(base_url=f"{HOST}/v1", api_key=os.getenv("OPENAI_API_KEY", "ollama"))
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "只回复：pong"}],
        max_tokens=128,
        temperature=0,
    )
    msg = resp.choices[0].message
    text = (msg.content or getattr(msg, "reasoning", None) or "").strip()
    print(f"model={model}")
    print("text:", text[:400])
    assert text
    print("OK: OpenAI SDK → Ollama /v1 可用（content 或 reasoning 非空）")

if __name__ == "__main__":
    main()
