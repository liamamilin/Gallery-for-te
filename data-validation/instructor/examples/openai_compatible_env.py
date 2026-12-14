#!/usr/bin/env python3
"""OpenAI 兼容环境变量：OPENAI_API_KEY / OPENAI_API_BASE(或 BASE_URL) / OPENAI_MODEL。

运行：python examples/openai_compatible_env.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络

任意兼容 Chat Completions 的网关（官方 OpenAI、Azure 兼容代理、本地 vLLM/Ollama 代理等）
只要接受同样的环境变量约定，本案例即可直接复用。
"""
from __future__ import annotations

import json
import os
from typing import Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

# 三件套：密钥必填（真实模式）；网关与模型可覆盖默认值
API_KEY = os.getenv("OPENAI_API_KEY")
API_BASE = os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not API_KEY
CALLS: list[dict] = []

TEXT = "联系人：韩梅梅，邮箱 han@example.com"
MOCK_REPLIES = [{"name": "韩梅梅", "email": "han@example.com"}]


class Contact(BaseModel):
    name: str = Field(description="姓名")
    email: Optional[str] = Field(default=None, description="邮箱")


def describe_env() -> None:
    print("环境探测:")
    print(f"  OPENAI_API_KEY  : {'已设置' if API_KEY else '未设置 → Mock'}")
    print(f"  OPENAI_API_BASE : {API_BASE or '(默认官方/SDK 内置)'}")
    print(f"  OPENAI_MODEL    : {MODEL}")


def make_client() -> instructor.Instructor:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")
        raw = OpenAI(
            api_key="mock",
            base_url="http://mock.local/v1",
            http_client=_mock_http_client(MOCK_REPLIES, CALLS),
        )
    else:
        # base_url=None 时 openai SDK 走默认 api.openai.com
        raw = OpenAI(api_key=API_KEY, base_url=API_BASE or None)
    return instructor.from_openai(raw)


def main() -> None:
    describe_env()
    client = make_client()
    contact = client.chat.completions.create(
        model=MODEL,
        response_model=Contact,
        messages=[{"role": "user", "content": f"抽取联系人：{TEXT}"}],
    )
    print("结果:", contact.model_dump())
    print("实际请求 model 字段:", CALLS[0]["model"] if USE_MOCK else MODEL)

    if USE_MOCK:
        assert contact.name == "韩梅梅" and contact.email == "han@example.com"
        assert CALLS[0]["model"] == MODEL
        print("OK: 客户端按环境变量组装；无 Key 时降级 Mock，有 Key 时指向兼容网关")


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
