#!/usr/bin/env python3
"""Anthropic Gallery：有 ANTHROPIC_API_KEY 走真实；否则 MockTransport。

anthropic>=2 使用 httpx2；旧版用 httpx。
"""
from __future__ import annotations

import json
import os
from typing import Any

from anthropic import Anthropic

try:
    import httpx2 as httpx  # anthropic 2.x
except ImportError:
    import httpx

DEFAULT_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")


def resolve_mode() -> str:
    if os.getenv("ANTHROPIC_FORCE_MOCK"):
        return "mock"
    if os.getenv("ANTHROPIC_API_KEY"):
        return "external"
    return "mock"


def _mock_handler(request: httpx.Request) -> httpx.Response:
    body = json.loads(request.content.decode() or "{}")
    if request.url.path.endswith("/messages") and body.get("stream"):
        chunks = [
            {
                "type": "message_start",
                "message": {
                    "id": "msg_mock",
                    "type": "message",
                    "role": "assistant",
                    "content": [],
                    "model": body.get("model", "mock"),
                    "stop_reason": None,
                    "stop_sequence": None,
                    "usage": {"input_tokens": 3, "output_tokens": 0},
                },
            },
            {
                "type": "content_block_start",
                "index": 0,
                "content_block": {"type": "text", "text": ""},
            },
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "text_delta", "text": "mock"},
            },
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "text_delta", "text": "-ok"},
            },
            {"type": "content_block_stop", "index": 0},
            {
                "type": "message_delta",
                "delta": {"stop_reason": "end_turn"},
                "usage": {"input_tokens": 3, "output_tokens": 2},
            },
            {"type": "message_stop"},
        ]
        parts = []
        for c in chunks:
            parts.append(f"event: {c['type']}\ndata: {json.dumps(c)}\n\n")
        return httpx.Response(
            200,
            headers={"content-type": "text/event-stream"},
            content="".join(parts).encode(),
        )

    tools = body.get("tools") or []
    if tools:
        content: list[dict[str, Any]] = [
            {
                "type": "tool_use",
                "id": "toolu_mock",
                "name": tools[0]["name"],
                "input": {"city": "杭州"},
            }
        ]
        stop = "tool_use"
    else:
        content = [{"type": "text", "text": "mock-ok"}]
        msgs = body.get("messages") or []
        blob = json.dumps(msgs, ensure_ascii=False)
        if "JSON" in blob or "json" in blob:
            content = [{"type": "text", "text": '{"city":"杭州","temp":26}'}]
        stop = "end_turn"

    return httpx.Response(
        200,
        json={
            "id": "msg_mock",
            "type": "message",
            "role": "assistant",
            "model": body.get("model", "mock"),
            "content": content,
            "stop_reason": stop,
            "usage": {"input_tokens": 3, "output_tokens": 2},
        },
    )


def make_client() -> tuple[Anthropic, str]:
    mode = resolve_mode()
    if mode == "mock":
        http = httpx.Client(transport=httpx.MockTransport(_mock_handler))
        return (
            Anthropic(
                api_key="mock",
                http_client=http,
                base_url="http://mock.anthropic.local",
            ),
            mode,
        )
    return Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"]), mode


def model() -> str:
    if resolve_mode() == "external":
        return os.getenv("ANTHROPIC_MODEL", DEFAULT_MODEL)
    return "claude-mock"


def text_of(message) -> str:
    parts = []
    for block in message.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    return "".join(parts)
