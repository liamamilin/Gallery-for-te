"""Shared local-model helpers for Smolagents Gallery examples."""

from __future__ import annotations

import os
from typing import Any


DEFAULT_BASE = "http://127.0.0.1:11434/v1"
DEFAULT_KEY = "ollama"
DEFAULT_MODEL = "qwen3.5:9b-mlx"


def apply_ollama_env() -> dict[str, str]:
    """Ensure OpenAI-compat env vars point at local Ollama when unset."""
    base = os.environ.setdefault("OPENAI_API_BASE", DEFAULT_BASE)
    key = os.environ.setdefault("OPENAI_API_KEY", DEFAULT_KEY)
    model = os.environ.setdefault("OPENAI_MODEL", DEFAULT_MODEL)
    return {"OPENAI_API_BASE": base, "OPENAI_API_KEY": key, "OPENAI_MODEL": model}


def make_openai_model(**kwargs: Any):
    """OpenAIModel against local Ollama (or any OpenAI-compatible server).

    Note: OpenAIServerModel is an alias of OpenAIModel in smolagents>=1.x.
    """
    from smolagents import OpenAIModel

    env = apply_ollama_env()
    params = {
        "model_id": env["OPENAI_MODEL"],
        "api_base": env["OPENAI_API_BASE"],
        "api_key": env["OPENAI_API_KEY"],
        "temperature": 0.1,
        "max_tokens": 1024,
    }
    params.update(kwargs)
    return OpenAIModel(**params)


def make_litellm_model(**kwargs: Any):
    """LiteLLMModel with openai/<model> routing to the same OpenAI-compat base."""
    from smolagents import LiteLLMModel

    env = apply_ollama_env()
    model_id = kwargs.pop("model_id", None) or f"openai/{env['OPENAI_MODEL']}"
    params = {
        "model_id": model_id,
        "api_base": env["OPENAI_API_BASE"],
        "api_key": env["OPENAI_API_KEY"],
        "temperature": 0.1,
        "max_tokens": 1024,
    }
    params.update(kwargs)
    return LiteLLMModel(**params)
