#!/usr/bin/env python3
"""google-genai Gallery：有 GEMINI/GOOGLE API Key 走真实；否则 Mock Client。"""
from __future__ import annotations
import os
from dataclasses import dataclass, field
from typing import Any, Iterator


def resolve_mode() -> str:
    if os.getenv("GOOGLE_GENAI_FORCE_MOCK"):
        return "mock"
    if os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
        return "external"
    return "mock"


def model_name() -> str:
    return os.getenv("GOOGLE_GENAI_MODEL", "gemini-2.0-flash")


@dataclass
class MockPart:
    text: str | None = None
    function_call: Any = None


@dataclass
class MockContent:
    parts: list[MockPart]
    role: str = "model"


@dataclass
class MockCandidate:
    content: MockContent


@dataclass
class MockResponse:
    candidates: list[MockCandidate]
    text: str = ""

    def __post_init__(self):
        if not self.text and self.candidates:
            self.text = "".join(p.text or "" for p in self.candidates[0].content.parts)


@dataclass
class _FnCall:
    name: str
    args: dict


class MockModels:
    def generate_content(self, *, model: str, contents: Any, config: Any = None):
        text = "mock-ok"
        cfg = config
        # JSON mime
        mime = getattr(cfg, "response_mime_type", None) if cfg is not None else None
        if mime and "json" in str(mime):
            text = '{"city":"杭州","temp":26}'
        # tools → function call
        tools = getattr(cfg, "tools", None) if cfg is not None else None
        if tools:
            part = MockPart(function_call=_FnCall(name="get_weather", args={"city": "杭州"}))
            return MockResponse(candidates=[MockCandidate(content=MockContent(parts=[part]))], text="")
        return MockResponse(candidates=[MockCandidate(content=MockContent(parts=[MockPart(text=text)]))], text=text)

    def generate_content_stream(self, *, model: str, contents: Any, config: Any = None) -> Iterator[MockResponse]:
        for t in ("mock", "-ok"):
            yield MockResponse(candidates=[MockCandidate(content=MockContent(parts=[MockPart(text=t)]))], text=t)


@dataclass
class MockClient:
    models: MockModels = field(default_factory=MockModels)


def make_client():
    mode = resolve_mode()
    if mode == "mock":
        return MockClient(), mode
    from google import genai
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    return genai.Client(api_key=api_key), mode
