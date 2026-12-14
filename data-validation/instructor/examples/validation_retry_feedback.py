#!/usr/bin/env python3
"""校验失败自动重试：第一次缺姓氏 → instructor 把 ValidationError 塞回 messages → 第二次成功。

运行：python examples/validation_retry_feedback.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field, field_validator

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = "Extract: Tom is 25 years old."
# 第 1 次故意不合格（缺空格），第 2 次合格 —— 模拟「模型先错后对」
MOCK_REPLIES = [
    {"name": "Tom", "age": 25},
    {"name": "Tom Smith", "age": 25},
]


class Person(BaseModel):
    name: str = Field(description="Full name with a space between first and last")
    age: int = Field(gt=0, lt=120, description="Age in years")

    @field_validator("name")
    @classmethod
    def name_must_have_space(cls, v: str) -> str:
        if " " not in v.strip():
            raise ValueError("Name must include first and last name")
        return v


def make_client() -> instructor.Instructor:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")
        raw = OpenAI(
            api_key="mock",
            base_url="http://mock.local/v1",
            http_client=_mock_http_client(MOCK_REPLIES, CALLS),
        )
    else:
        raw = OpenAI(
            api_key=os.environ["OPENAI_API_KEY"],
            base_url=os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None,
        )
    return instructor.from_openai(raw)


def main() -> None:
    client = make_client()
    person = client.chat.completions.create(
        model=MODEL,
        response_model=Person,
        max_retries=2,  # 首次 + 最多 2 次校验重试
        messages=[{"role": "user", "content": TEXT}],
    )
    print("结果:", person.model_dump())
    print("HTTP 调用次数:", len(CALLS) if USE_MOCK else "(真实服务未统计)")

    if USE_MOCK:
        assert len(CALLS) == 2, "应先失败再成功，正好 2 次请求"
        assert person.name == "Tom Smith" and person.age == 25
        # 第 2 次 messages 会追加 assistant tool_call + 带 ValidationError 的反馈
        assert len(CALLS[1]["messages"]) > len(CALLS[0]["messages"])
        joined = json.dumps(CALLS[1]["messages"], ensure_ascii=False)
        assert "Name must include first and last name" in joined
        print("OK: 第 1 次校验失败后，instructor 把错误反馈给模型并成功重试")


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
