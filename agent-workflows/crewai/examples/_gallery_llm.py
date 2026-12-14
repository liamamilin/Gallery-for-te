"""Gallery 共享：本机 Ollama / OpenAI 兼容 LLM 工厂。"""

from __future__ import annotations

import os

from crewai import LLM


def apply_ollama_env() -> None:
    """写入 OpenAI 兼容环境变量（部分依赖仍读这些键）。"""
    os.environ.setdefault("OPENAI_API_BASE", "http://127.0.0.1:11434/v1")
    os.environ.setdefault("OPENAI_API_KEY", "ollama")
    os.environ.setdefault("OPENAI_MODEL", "qwen3.5:9b-mlx")
    os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
    os.environ.setdefault("OTEL_SDK_DISABLED", "true")


def gallery_llm(*, temperature: float = 0.3) -> LLM:
    """返回绑定本机 Ollama 的 crewai.LLM。

    优先使用官方 ollama/ 前缀 + base_url（docs.crewai.com LLM / llm-connections）。
    也可用 OPENAI_MODEL / OPENAI_API_BASE / OPENAI_API_KEY 覆盖。
    """
    apply_ollama_env()
    model_name = os.environ.get("OPENAI_MODEL", "qwen3.5:9b-mlx")
    if "/" not in model_name:
        model = f"ollama/{model_name}"
    else:
        model = model_name
    base = os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:11434/v1")
    # CrewAI ollama provider 会规范化 host；去掉尾部 /v1 亦可
    if base.rstrip("/").endswith("/v1"):
        base = base.rstrip("/")[:-3] or "http://127.0.0.1:11434"
    return LLM(
        model=model,
        base_url=base,
        api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
        temperature=temperature,
        context_window_size=int(os.environ.get("CREWAI_CONTEXT_WINDOW", "32768")),
    )


def openai_compat_llm(*, temperature: float = 0.3) -> LLM:
    """显式走 OpenAI 兼容网关（custom_openai=True），适合任意 /v1 端点。"""
    apply_ollama_env()
    model_name = os.environ.get("OPENAI_MODEL", "qwen3.5:9b-mlx")
    # custom_openai 通常用 openai/<id> 或裸模型名；此处用 openai/ 前缀
    if model_name.startswith("ollama/"):
        model_name = model_name.split("/", 1)[1]
    model = model_name if model_name.startswith("openai/") else f"openai/{model_name}"
    return LLM(
        model=model,
        base_url=os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:11434/v1"),
        api_key=os.environ.get("OPENAI_API_KEY", "ollama"),
        temperature=temperature,
        custom_openai=True,
        context_window_size=int(os.environ.get("CREWAI_CONTEXT_WINDOW", "32768")),
    )
