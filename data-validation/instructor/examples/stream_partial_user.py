#!/usr/bin/env python3
"""流式字段填充：create_partial 在 JSON 还没拼完时就 yield 中间快照（缺字段为 None）。

运行：python examples/stream_partial_user.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os
from typing import Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = "李雷，28 岁，住在杭州。"
MOCK_REPLIES = [{"name": "李雷", "age": 28, "city": "杭州"}]


class UserInfo(BaseModel):
    name: Optional[str] = Field(default=None, description="姓名")
    age: Optional[int] = Field(default=None, description="年龄")
    city: Optional[str] = Field(default=None, description="城市")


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
    snapshots = []
    # create_partial：内部 stream=True，每收到更多 JSON 就 yield 一次当前可解析快照
    for partial in client.create_partial(
        model=MODEL,
        response_model=UserInfo,
        messages=[{"role": "user", "content": f"抽取用户：{TEXT}"}],
    ):
        snapshots.append(partial.model_dump())
        print("snapshot:", partial.model_dump())

    final = snapshots[-1]
    print("最终:", final)

    if USE_MOCK:
        assert CALLS[0].get("stream") is True
        assert len(snapshots) >= 2, "流式应产生多个中间快照"
        assert final == {"name": "李雷", "age": 28, "city": "杭州"}
        # 早期快照至少有一个字段仍是 None（chunk 切分导致）
        assert any(any(v is None for v in s.values()) for s in snapshots[:-1])
        print("OK: create_partial 在完整 JSON 到达前就给出可用中间对象")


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
