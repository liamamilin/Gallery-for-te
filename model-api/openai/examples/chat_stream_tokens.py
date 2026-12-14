#!/usr/bin/env python3
"""流式 Chat Completions：边收 delta.content 边打印，最后汇总。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model

PROMPT = "用中文写一句关于可观测性的短句，不超过 30 字。"

def main() -> None:
    client, mode = make_client()
    model = chat_model()
    print(f"[mode={mode}] model={model}")
    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=256,
        stream=True,
        temperature=0,
    )
    parts: list[str] = []
    print("stream:", end=" ", flush=True)
    for chunk in stream:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        piece = delta.content or getattr(delta, "reasoning", None) or ""
        if piece:
            print(piece, end="", flush=True)
            parts.append(piece)
    print()
    gathered = "".join(parts).strip()
    print("gathered:", gathered[:500])
    assert gathered, "流式未收到任何文本 delta"
    print("OK: stream=True 收到增量并汇总")

if __name__ == "__main__":
    main()
