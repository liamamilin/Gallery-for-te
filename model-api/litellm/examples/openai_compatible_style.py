#!/usr/bin/env python3
"""OpenAI 风格：自定义 api_base 的 openai/ 前缀或直连 ollama 路由。"""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import OLLAMA, CHAT, require_backend
import litellm

def main():
    require_backend()
    # 使用 openai/ 前缀指向 Ollama 的 OpenAI 兼容端口
    model = f"openai/{CHAT}"
    r = litellm.completion(
        model=model,
        api_base=f"{OLLAMA}/v1",
        api_key=os.getenv("OPENAI_API_KEY", "ollama"),
        messages=[{"role": "user", "content": "只输出：compat-ok"}],
        max_tokens=64,
        temperature=0,
    )
    text = r.choices[0].message.content or getattr(r.choices[0].message, "reasoning_content", None) or ""
    print("model=", model)
    print("reply:", text)
    assert str(text).strip()
    print("OK: openai/ 前缀 + api_base=/v1 调用成功")

if __name__ == "__main__":
    main()
