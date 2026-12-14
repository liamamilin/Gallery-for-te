"""LiteLLM Gallery 运行时。"""
from __future__ import annotations

import os
import urllib.request
import urllib.error

OLLAMA = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
CHAT = os.getenv("OLLAMA_CHAT_MODEL", "qwen3.5:2b")


def ollama_up() -> bool:
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=1.5) as r:
            return r.status == 200
    except Exception:
        return False


def default_model() -> str:
    if os.getenv("LITELLM_MODEL"):
        return os.environ["LITELLM_MODEL"]
    if os.getenv("OPENAI_API_KEY") and not ollama_up():
        return os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return f"ollama/{CHAT}"


def completion_kwargs() -> dict:
    model = default_model()
    kw: dict = {
        "model": model,
        "temperature": 0,
        "max_tokens": 64,
    }
    if model.startswith("ollama/"):
        kw["api_base"] = OLLAMA
        kw["extra_body"] = {"think": False}
    elif os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL"):
        kw["api_base"] = os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL")
    return kw


def require_backend() -> str:
    model = default_model()
    if model.startswith("ollama/") and not ollama_up():
        raise SystemExit("需要本机 Ollama 或设置 OPENAI_API_KEY / LITELLM_MODEL")
    if not model.startswith("ollama/") and not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("非 ollama 模型需要 OPENAI_API_KEY")
    return model
