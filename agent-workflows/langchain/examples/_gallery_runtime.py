"""Shared helpers for Gallery V2 examples. Prefer copying patterns, not importing across cases when teaching independence; cases MAY import this module for local Ollama defaults."""

from __future__ import annotations

import os


def ollama_env() -> dict[str, str]:
    """Return env defaults for OpenAI-compatible Ollama."""
    return {
        "OPENAI_API_BASE": os.environ.get("OPENAI_API_BASE", "http://127.0.0.1:11434/v1"),
        "OPENAI_API_KEY": os.environ.get("OPENAI_API_KEY", "ollama"),
        "OPENAI_MODEL": os.environ.get("OPENAI_MODEL", "qwen3.5:9b-mlx"),
        "OPENAI_EMBED_MODEL": os.environ.get("OPENAI_EMBED_MODEL", "bge-m3:latest"),
    }


def apply_ollama_env() -> dict[str, str]:
    cfg = ollama_env()
    for k, v in cfg.items():
        os.environ.setdefault(k, v)
    # langchain-openai reads OPENAI_BASE_URL in recent versions
    os.environ.setdefault("OPENAI_BASE_URL", cfg["OPENAI_API_BASE"])
    return cfg


def chat_model_string() -> str:
    apply_ollama_env()
    # create_agent accepts provider:model — openai works with local OpenAI-compatible servers
    return f"openai:{os.environ['OPENAI_MODEL']}"
