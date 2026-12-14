#!/usr/bin/env python3
"""Chat Completions：发一条用户消息，打印助手回复。"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model, message_text

PROMPT = "用中文一句话解释什么是向量嵌入，不超过 40 字。"

def main() -> None:
    client, mode = make_client()
    model = chat_model()
    print(f"[mode={mode}] model={model}")
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": PROMPT}],
        max_tokens=256,
        temperature=0,
    )
    text = message_text(resp.choices[0].message).strip()
    print("reply:", text[:500])
    print("usage:", resp.usage)
    assert text, "助手文本为空（若接 Ollama 思考模型，请加大 max_tokens 或换非思考模型）"
    print("OK: chat.completions.create 返回非空文本")

if __name__ == "__main__":
    main()
