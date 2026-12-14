#!/usr/bin/env python3
"""Responses API：client.responses.create（官方稳定入口；本机 Ollama 通常不支持）。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model, resolve_mode

def main() -> None:
    mode = resolve_mode()
    # Ollama OpenAI 兼容层通常没有 /v1/responses → 强制走 Mock 以演示 SDK 形状，避免假成功
    if mode == "local" and not os.getenv("OPENAI_API_KEY"):
        os.environ["OPENAI_FORCE_MOCK"] = "1"
        mode_note = "mock-forced (Ollama 无 Responses)"
    else:
        mode_note = mode
    client, mode = make_client()
    model = chat_model() if mode != "mock" else os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    print(f"[mode={mode} / {mode_note}] model={model}")
    try:
        resp = client.responses.create(
            model=model,
            input="用一个英文单词回答：ping 的对义短回复是什么？只输出该单词。",
        )
        text = getattr(resp, "output_text", None) or ""
        if not text and getattr(resp, "output", None):
            # 兜底拼接
            for item in resp.output:
                for c in getattr(item, "content", []) or []:
                    text += getattr(c, "text", "") or ""
        print("output_text:", text)
        assert text
        print("OK: responses.create 返回文本")
        if "mock" in mode_note or mode == "mock":
            print("NOTE: 本机无官方 Responses 端点时用 Mock 验证 SDK 调用形状，非 OpenAI 云实测")
    except Exception as e:
        print(f"RESPONSES_ERROR: {type(e).__name__}: {e}")
        print("PARTIAL/UNVERIFIED: 当前端点不支持 Responses API")
        raise

if __name__ == "__main__":
    main()
