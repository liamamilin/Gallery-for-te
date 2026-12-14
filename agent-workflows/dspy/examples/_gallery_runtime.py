"""DSPy Gallery 共享运行时：本地 Ollama OpenAI 兼容 LM。"""

from __future__ import annotations

import os

import dspy

DEFAULT_MODEL = "qwen3.5:9b-mlx"
FALLBACK_MODEL = "qwen3.5:2b"
DEFAULT_BASE = "http://127.0.0.1:11434/v1"


def configure_lm(*, model: str | None = None, temperature: float = 0.0, max_tokens: int = 1024) -> dspy.LM:
    """配置全局 LM，返回 lm 实例便于调试。"""
    name = model or os.environ.get("DSPY_MODEL") or os.environ.get("OPENAI_MODEL") or DEFAULT_MODEL
    if not name.startswith("openai/"):
        name = f"openai/{name}"
    api_base = os.environ.get("OPENAI_API_BASE", DEFAULT_BASE)
    api_key = os.environ.get("OPENAI_API_KEY", "ollama")
    lm = dspy.LM(
        name,
        api_base=api_base,
        api_key=api_key,
        model_type="chat",
        temperature=temperature,
        max_tokens=max_tokens,
    )
    dspy.configure(lm=lm)
    return lm
