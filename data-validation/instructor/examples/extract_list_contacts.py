#!/usr/bin/env python3
"""列表提取：同一段文字里有多个人，用 List[Contact] 或「包装模型」一次抽全。

运行：python examples/extract_list_contacts.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import json
import os
from typing import List, Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = """会议纪要参会人：产品经理王芳（wangfang@example.com，电话 13800001111）；
后端工程师陈伟（chenwei@example.com）；设计师刘洋，联系方式暂缺。"""

_PEOPLE = [
    {"name": "王芳", "role": "产品经理", "email": "wangfang@example.com", "phone": "13800001111"},
    {"name": "陈伟", "role": "后端工程师", "email": "chenwei@example.com", "phone": None},
    {"name": "刘洋", "role": "设计师", "email": None, "phone": None},
]
# 注意：response_model=List[X] 时 instructor 内部会包成 {"tasks": [...]}，所以第 1、3 条 Mock 回复是这个形状
MOCK_REPLIES = [{"tasks": _PEOPLE}, {"contacts": _PEOPLE}, {"tasks": []}]


class Contact(BaseModel):
    name: str
    role: Optional[str] = Field(default=None, description="职位/角色")
    email: Optional[str] = None
    phone: Optional[str] = Field(default=None, description="手机号；文本没写就 null，不要编造")


class Directory(BaseModel):
    """写法二：自己定义包装模型，可以同时带上额外字段。"""

    contacts: List[Contact] = Field(description="文本中出现的全部联系人")


def make_client() -> instructor.Instructor:
    if USE_MOCK:
        print("[MOCK 模式] 未设置 OPENAI_API_KEY：使用脚本化的离线假服务。")
        raw = OpenAI(api_key="mock", base_url="http://mock.local/v1",
                     http_client=_mock_http_client(MOCK_REPLIES, CALLS))
    else:
        raw = OpenAI(api_key=os.environ["OPENAI_API_KEY"],
                     base_url=os.getenv("OPENAI_API_BASE") or os.getenv("OPENAI_BASE_URL") or None)
    return instructor.from_openai(raw)


def main() -> None:
    client = make_client()
    msgs = [{"role": "user", "content": f"抽取文中所有联系人：\n{TEXT}"}]

    # 写法一：直接 List[Contact]
    people = client.chat.completions.create(model=MODEL, response_model=List[Contact], messages=msgs)
    print(f"[List[Contact]] 共 {len(people)} 人:", [p.name for p in people])

    # 写法二：包装模型 Directory
    directory = client.chat.completions.create(model=MODEL, response_model=Directory, messages=msgs)
    print(f"[Directory]     共 {len(directory.contacts)} 人:", [c.name for c in directory.contacts])

    # 空列表是合法结果：文本里没人时不应报错
    nobody = client.chat.completions.create(
        model=MODEL, response_model=List[Contact],
        messages=[{"role": "user", "content": "抽取联系人：今天天气不错。"}],
    )
    print("[无联系人文本] 结果:", nobody)

    if USE_MOCK:
        assert [p.name for p in people] == ["王芳", "陈伟", "刘洋"]
        assert directory.contacts[2].phone is None and nobody == []
        names = [c["tools"][0]["function"]["name"] for c in CALLS]
        print("三次请求的 tool 名:", names)
        assert names == ["IterableContact", "Directory", "IterableContact"]
        print("OK: List[Contact] 与包装模型都能抽全；空列表不报错")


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
            pieces = [text[i:i + 8] for i in range(0, len(text), 8)]
            if tools:
                head = {"role": "assistant", "tool_calls": [{"index": 0, "id": "call_1", "type": "function", "function": {"name": name, "arguments": ""}}]}
                deltas = [head] + [{"tool_calls": [{"index": 0, "function": {"arguments": p}}]} for p in pieces]
                last = "tool_calls"
            else:
                deltas = [{"role": "assistant", "content": ""}] + [{"content": p} for p in pieces]
                last = "stop"
            chunks = [{"id": "c", "object": "chat.completion.chunk", "created": 0, "model": "mock",
                       "choices": [{"index": 0, "delta": d, "finish_reason": None}]} for d in deltas]
            chunks.append({"id": "c", "object": "chat.completion.chunk", "created": 0, "model": "mock",
                           "choices": [{"index": 0, "delta": {}, "finish_reason": last}]})
            return _sse(chunks)
        if tools:
            msg = {"role": "assistant", "content": None,
                   "tool_calls": [{"id": "call_1", "type": "function", "function": {"name": name, "arguments": text}}]}
            finish = "tool_calls"
        else:
            msg, finish = {"role": "assistant", "content": text}, "stop"
        return httpx.Response(200, json={
            "id": "mock-1", "object": "chat.completion", "created": 0, "model": "mock",
            "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
            "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18}})

    transport = httpx.MockTransport(handler)
    return httpx.AsyncClient(transport=transport) if is_async else httpx.Client(transport=transport)

if __name__ == "__main__":
    main()
