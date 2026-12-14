#!/usr/bin/env python3
"""解析 OPENAI_API_KEY / BASE / MODEL，或回退到本机 Ollama OpenAI 兼容端点。"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, chat_model, resolve_mode

def main() -> None:
    client, mode = make_client()
    model = chat_model()
    print(f"mode={mode}")
    print(f"base_url={client.base_url}")
    print(f"model={model}")
    print(f"OPENAI_API_KEY set={bool(os.getenv('OPENAI_API_KEY'))}")
    print(f"OPENAI_API_BASE={os.getenv('OPENAI_API_BASE') or os.getenv('OPENAI_BASE_URL') or ''}")
    assert mode in ("local", "external", "mock")
    assert str(client.base_url)
    print("OK: 客户端已按环境变量 / Ollama / Mock 优先级解析")

if __name__ == "__main__":
    main()
