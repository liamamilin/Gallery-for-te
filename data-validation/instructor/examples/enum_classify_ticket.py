#!/usr/bin/env python3
"""枚举分类：把用户工单文本映射到固定 TicketCategory，并附带置信度与理由。

运行：python examples/enum_classify_ticket.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os
from enum import Enum

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = "昨天付了会员费，银行卡扣了钱，但是账号还是显示未开通，请尽快处理退款或开通。"
MOCK_REPLIES = [
    {
        "category": "billing",
        "confidence": 0.86,
        "rationale": "涉及扣款与会员开通状态，属于计费/支付问题。",
    }
]


class TicketCategory(str, Enum):
    billing = "billing"
    technical = "technical"
    account = "account"
    other = "other"


class TicketLabel(BaseModel):
    category: TicketCategory = Field(description="工单类别，必须是枚举之一")
    confidence: float = Field(ge=0, le=1, description="0~1 置信度")
    rationale: str = Field(description="一句话中文理由，引用原文线索")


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
    label = client.chat.completions.create(
        model=MODEL,
        response_model=TicketLabel,
        messages=[
            {
                "role": "system",
                "content": "你是客服分流助手。只在给定枚举中选择类别，不要发明新类别。",
            },
            {"role": "user", "content": f"分类以下工单：\n{TEXT}"},
        ],
    )
    print(label.model_dump_json(indent=2))
    print("category 类型:", type(label.category).__name__, "→", label.category)

    if USE_MOCK:
        schema = CALLS[0]["tools"][0]["function"]["parameters"]
        # Enum 会出现在 $defs 或属性 enum 列表中
        dumped = json.dumps(schema)
        assert "billing" in dumped and "technical" in dumped
        assert label.category is TicketCategory.billing
        assert 0 <= label.confidence <= 1
        print("OK: 工单被约束到 TicketCategory 枚举，输出可直接用于路由")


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
