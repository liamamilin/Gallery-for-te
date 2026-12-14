#!/usr/bin/env python3
"""同一 Pydantic 模型，对比 Mode.TOOLS（默认）与 Mode.JSON 的请求形态。

运行：python examples/mode_json_vs_tools.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS_TOOLS: list[dict] = []
CALLS_JSON: list[dict] = []

TEXT = "书名《深入理解计算机系统》，作者 Randal E. Bryant，年份 2016。"
PAYLOAD = {"title": "深入理解计算机系统", "author": "Randal E. Bryant", "year": 2016}


class Book(BaseModel):
    title: str = Field(description="书名")
    author: str = Field(description="作者")
    year: int = Field(description="出版年份")


def make_client(mode: instructor.Mode, record: list) -> instructor.Instructor:
    if USE_MOCK:
        raw = OpenAI(
            api_key="mock",
            base_url="http://mock.local/v1",
            http_client=_mock_http_client([PAYLOAD], record),
        )
    else:
        raw = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None,
        )
    return instructor.from_openai(raw, mode=mode)


def main() -> None:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")

    msgs = [{"role": "user", "content": f"抽取图书信息：{TEXT}"}]

    tools_client = make_client(instructor.Mode.TOOLS, CALLS_TOOLS)
    book_tools = tools_client.chat.completions.create(
        model=MODEL, response_model=Book, messages=msgs
    )

    json_client = make_client(instructor.Mode.JSON, CALLS_JSON)
    book_json = json_client.chat.completions.create(
        model=MODEL, response_model=Book, messages=msgs
    )

    print("[TOOLS] ", book_tools.model_dump())
    print("[JSON]  ", book_json.model_dump())

    if USE_MOCK:
        t, j = CALLS_TOOLS[0], CALLS_JSON[0]
        print("TOOLS 请求含 tools:", bool(t.get("tools")), "| tool_choice:", t.get("tool_choice"))
        print("JSON  请求 response_format:", j.get("response_format"), "| 含 tools:", "tools" in j)
        # instructor 会在实例上挂 _raw_response 等私有字段，用 model_dump 比业务字段
        assert book_tools.model_dump() == book_json.model_dump() == PAYLOAD
        assert t.get("tools") and j.get("response_format", {}).get("type") == "json_object"
        assert "tools" not in j
        print("OK: 两种 Mode 得到同一 Book；TOOLS 走 function calling，JSON 走 response_format=json_object")


# ════════════════════════════════════════════════════════════════════
# 离线 Mock：仅在没有 OPENAI_API_KEY 时使用。
# 它是一个「按脚本回复」的 OpenAI 兼容假服务（httpx.MockTransport），
# instructor 仍然真实执行 schema 注入 → 响应解析 → Pydantic 校验 → 重试；
# 只有「模型的回答」是预先写好的。它不能证明真实 LLM 的抽取质量。
# ════════════════════════════════════════════════════════════════════
def _mock_http_client(replies, record, *, is_async=False):
    import httpx

    queue = [] if callable(replies) else list(replies)

    def _sse(chunks):
        body = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
        return httpx.Response(200, headers={"content-type": "text/event-stream"}, content=body.encode())

    def handler(request):
        body = json.loads(request.content)
        record.append(body)
        reply = replies(body) if callable(replies) else queue.pop(0)
        text = reply if isinstance(reply, str) else json.dumps(reply, ensure_ascii=False)
        tools = body.get("tools")
        name = tools[0]["function"]["name"] if tools else None
        if body.get("stream"):
            pieces = [text[i : i + 8] for i in range(0, len(text), 8)]
            if tools:
                head = {
                    "role": "assistant",
                    "tool_calls": [
                        {"index": 0, "id": "call_1", "type": "function", "function": {"name": name, "arguments": ""}}
                    ],
                }
                deltas = [head] + [{"tool_calls": [{"index": 0, "function": {"arguments": p}}]} for p in pieces]
                last = "tool_calls"
            else:
                deltas = [{"role": "assistant", "content": ""}] + [{"content": p} for p in pieces]
                last = "stop"
            chunks = [
                {
                    "id": "c",
                    "object": "chat.completion.chunk",
                    "created": 0,
                    "model": "mock",
                    "choices": [{"index": 0, "delta": d, "finish_reason": None}],
                }
                for d in deltas
            ]
            chunks.append(
                {
                    "id": "c",
                    "object": "chat.completion.chunk",
                    "created": 0,
                    "model": "mock",
                    "choices": [{"index": 0, "delta": {}, "finish_reason": last}],
                }
            )
            return _sse(chunks)
        if tools:
            msg = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {"id": "call_1", "type": "function", "function": {"name": name, "arguments": text}}
                ],
            }
            finish = "tool_calls"
        else:
            msg, finish = {"role": "assistant", "content": text}, "stop"
        return httpx.Response(
            200,
            json={
                "id": "mock-1",
                "object": "chat.completion",
                "created": 0,
                "model": "mock",
                "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18},
            },
        )

    transport = httpx.MockTransport(handler)
    return httpx.AsyncClient(transport=transport) if is_async else httpx.Client(transport=transport)


if __name__ == "__main__":
    main()
