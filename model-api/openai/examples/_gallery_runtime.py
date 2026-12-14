"""OpenAI Gallery 运行时：解析客户端，优先真实 Key，其次本机 Ollama，否则 Mock。"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

from openai import OpenAI

DEFAULT_CHAT_MODEL = os.getenv("OPENAI_MODEL") or os.getenv("OLLAMA_CHAT_MODEL") or "qwen3.5:2b"
DEFAULT_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL") or "nomic-embed-text"
OLLAMA_V1 = os.getenv("OLLAMA_OPENAI_BASE", "http://127.0.0.1:11434/v1")


def ollama_up(timeout: float = 1.5) -> bool:
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=timeout) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def resolve_mode() -> str:
    if os.getenv("OPENAI_FORCE_MOCK"):
        return "mock"
    if os.getenv("OPENAI_API_KEY"):
        base = os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or ""
        if "127.0.0.1" in base or "localhost" in base:
            return "local"
        return "external"
    if ollama_up():
        return "local"
    return "mock"


def _mock_client() -> OpenAI:
    import httpx

    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        body = json.loads(request.content.decode() or "{}")
        if path.endswith("/embeddings"):
            raw = body.get("input")
            n = len(raw) if isinstance(raw, list) else 1
            return httpx.Response(
                200,
                json={
                    "object": "list",
                    "data": [{"object": "embedding", "index": i, "embedding": [0.1, 0.2, 0.3]} for i in range(n)],
                    "model": body.get("model", "mock-embed"),
                    "usage": {"prompt_tokens": 1, "total_tokens": 1},
                },
            )
        if path.endswith("/responses"):
            return httpx.Response(
                200,
                json={
                    "id": "resp_mock",
                    "object": "response",
                    "status": "completed",
                    "output_text": "mock-ok",
                    "output": [{"type": "message", "content": [{"type": "output_text", "text": "mock-ok"}]}],
                },
            )
        if body.get("stream"):
            chunks = [
                {"id": "chatcmpl-mock", "object": "chat.completion.chunk", "choices": [{"delta": {"role": "assistant"}, "index": 0}]},
                {"id": "chatcmpl-mock", "object": "chat.completion.chunk", "choices": [{"delta": {"content": "mock"}, "index": 0}]},
                {
                    "id": "chatcmpl-mock",
                    "object": "chat.completion.chunk",
                    "choices": [{"delta": {"content": "-ok"}, "index": 0, "finish_reason": "stop"}],
                },
            ]
            sse = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
            return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=sse.encode())

        msg: dict[str, Any] = {"role": "assistant", "content": "mock-ok"}
        if body.get("tools"):
            fname = body["tools"][0]["function"]["name"]
            msg = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_mock",
                        "type": "function",
                        "function": {"name": fname, "arguments": "{\"city\":\"杭州\"}"},
                    }
                ],
            }
        rf = body.get("response_format") or {}
        if rf.get("type") in ("json_schema", "json_object"):
            msg = {"role": "assistant", "content": "{\"city\":\"杭州\",\"temp\":26,\"unit\":\"C\"}"}
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-mock",
                "object": "chat.completion",
                "choices": [{"index": 0, "message": msg, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            },
        )

    http = httpx.Client(transport=httpx.MockTransport(handler))
    return OpenAI(api_key="mock", base_url="http://mock.local/v1", http_client=http)


def make_client(*, for_embeddings: bool = False) -> tuple[OpenAI, str]:
    """返回 (client, mode)。mode ∈ local|external|mock。"""
    del for_embeddings  # 预留
    mode = resolve_mode()
    if mode == "mock":
        return _mock_client(), "mock"
    if os.getenv("OPENAI_API_KEY"):
        base = os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None
        return OpenAI(api_key=os.environ["OPENAI_API_KEY"], base_url=base), mode
    # 无 Key → Ollama OpenAI 兼容
    return OpenAI(api_key="ollama", base_url=OLLAMA_V1), "local"


def message_text(message: Any) -> str:
    """兼容思考模型：content 为空时回退 reasoning。"""
    content = getattr(message, "content", None) or ""
    if content:
        return str(content)
    reasoning = getattr(message, "reasoning", None) or ""
    return str(reasoning)


def chat_model() -> str:
    if resolve_mode() == "external":
        return os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return DEFAULT_CHAT_MODEL


def embed_model() -> str:
    if resolve_mode() == "external":
        return os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
    return DEFAULT_EMBED_MODEL
