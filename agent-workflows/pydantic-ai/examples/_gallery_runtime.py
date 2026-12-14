"""共享运行时：本地 Ollama / OpenAI 兼容端点 / TestModel。"""

from __future__ import annotations

import os
from typing import Any


def apply_ollama_env() -> None:
    """写入本画廊默认的本地 Ollama 环境变量（可被已有环境覆盖）。"""
    os.environ.setdefault("OPENAI_API_BASE", "http://127.0.0.1:11434/v1")
    os.environ.setdefault("OPENAI_API_KEY", "ollama")
    os.environ.setdefault("OPENAI_MODEL", "qwen3.5:9b-mlx")
    os.environ.setdefault("OLLAMA_BASE_URL", os.environ["OPENAI_API_BASE"])
    os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
    os.environ.setdefault("PYDANTIC_AI_NO_VERSION_CHECK", "1")


def model_name() -> str:
    return os.environ.get("OPENAI_MODEL") or os.environ.get("OLLAMA_MODEL") or "qwen3.5:2b"


def gallery_model() -> Any:
    """返回连本机 Ollama 的 OllamaModel（OpenAI 兼容 Chat Completions）。"""
    from pydantic_ai.models.ollama import OllamaModel
    from pydantic_ai.providers.ollama import OllamaProvider

    apply_ollama_env()
    base = os.environ.get("OLLAMA_BASE_URL") or os.environ.get("OPENAI_API_BASE") or "http://127.0.0.1:11434/v1"
    api_key = os.environ.get("OLLAMA_API_KEY") or os.environ.get("OPENAI_API_KEY") or "ollama"
    return OllamaModel(
        model_name(),
        provider=OllamaProvider(base_url=base, api_key=api_key),
    )


def use_test_model() -> bool:
    """GALLERY_USE_TEST_MODEL=1 时强制走 TestModel（确定性本地）。"""
    return os.environ.get("GALLERY_USE_TEST_MODEL", "").strip() in {"1", "true", "yes"}


def resolve_model(*, test_text: str | None = None) -> Any:
    """优先 TestModel（若开关打开），否则本机 Ollama。"""
    if use_test_model():
        from pydantic_ai.models.test import TestModel

        kwargs: dict[str, Any] = {}
        if test_text is not None:
            kwargs["custom_output_text"] = test_text
        return TestModel(**kwargs)
    return gallery_model()
