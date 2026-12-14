"""Ollama Gallery 运行时：探测本机服务与默认模型。"""
from __future__ import annotations

import os
import urllib.error
import urllib.request

HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434").rstrip("/")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen3.5:2b")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")


def require_ollama(timeout: float = 2.0) -> str:
    try:
        with urllib.request.urlopen(f"{HOST}/api/tags", timeout=timeout) as resp:
            if resp.status != 200:
                raise RuntimeError(f"Ollama HTTP {resp.status}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise SystemExit(
            f"本机 Ollama 不可用 ({HOST}): {e}\n请先启动 ollama serve，或设置 OLLAMA_HOST。"
        ) from e
    return HOST


def list_model_names() -> list[str]:
    import json

    require_ollama()
    with urllib.request.urlopen(f"{HOST}/api/tags", timeout=5) as resp:
        data = json.load(resp)
    return [m["name"] for m in data.get("models", [])]


def pick_chat_model() -> str:
    names = list_model_names()
    if CHAT_MODEL in names or any(n.startswith(CHAT_MODEL.split(":")[0]) and CHAT_MODEL in n for n in names):
        # exact or listed
        for n in names:
            if n == CHAT_MODEL or n.startswith(CHAT_MODEL):
                return n
    if names:
        # 优先非 embed 名
        for n in names:
            if "embed" not in n.lower():
                return n
        return names[0]
    raise SystemExit("Ollama 已启动但没有任何本地模型，请先 ollama pull …")


def pick_embed_model() -> str:
    names = list_model_names()
    for cand in (EMBED_MODEL, "nomic-embed-text:latest", "nomic-embed-text", "bge-m3:latest", "bge-m3"):
        for n in names:
            if n == cand or n.startswith(cand.split(":")[0]):
                if "embed" in n.lower() or n.startswith("bge") or n.startswith("nomic"):
                    return n
    for n in names:
        if "embed" in n.lower() or n.startswith("bge") or n.startswith("nomic"):
            return n
    raise SystemExit("未找到嵌入模型；请 ollama pull nomic-embed-text")
