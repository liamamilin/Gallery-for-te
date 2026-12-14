#!/usr/bin/env python3
"""嵌套 Pydantic 模型 + Enum + 日期：把一段发票文字抽成结构化 Invoice。

运行：python examples/extract_nested_invoice.py
- 设置 OPENAI_API_KEY（可选 OPENAI_API_BASE / OPENAI_MODEL）→ 调真实 OpenAI 兼容服务
- 不设置 → 自动进入离线 Mock 模式（见文件底部说明），无需网络
"""
from __future__ import annotations

import datetime
import json
import os
from enum import Enum
from typing import List, Optional

import instructor
from openai import OpenAI
from pydantic import BaseModel, Field

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
USE_MOCK = not os.getenv("OPENAI_API_KEY")
CALLS: list[dict] = []

TEXT = """发票号 INV-2026-0042，开票日期 2026-03-15，币种人民币。
购买方：杭州星河科技有限公司，地址：浙江省杭州市余杭区文一西路 998 号（邮编 311121）。
明细：
1. 机械键盘 x 2，单价 399 元
2. 27 寸显示器 x 1，单价 1599.5 元
备注：请在 30 日内付款。"""

MOCK_REPLIES = [{
    "invoice_no": "INV-2026-0042",
    "issue_date": "2026-03-15",
    "currency": "CNY",
    "buyer": {"company": "杭州星河科技有限公司",
              "address": {"province": "浙江省", "city": "杭州市", "street": "余杭区文一西路 998 号", "postcode": "311121"}},
    "items": [{"name": "机械键盘", "quantity": 2, "unit_price": 399.0},
              {"name": "27 寸显示器", "quantity": 1, "unit_price": 1599.5}],
    "note": "请在 30 日内付款",
}]


class Currency(str, Enum):
    CNY = "CNY"
    USD = "USD"
    EUR = "EUR"


class Address(BaseModel):
    province: Optional[str] = Field(default=None, description="省/直辖市")
    city: Optional[str] = Field(default=None, description="市")
    street: Optional[str] = Field(default=None, description="区县及街道门牌")
    postcode: Optional[str] = Field(default=None, description="邮编；没有则为 null")


class Buyer(BaseModel):
    company: str = Field(description="购买方公司全称")
    address: Address


class LineItem(BaseModel):
    name: str
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0, description="单价，数字，不含币种符号")


class Invoice(BaseModel):
    invoice_no: str
    issue_date: datetime.date = Field(description="ISO 日期 YYYY-MM-DD")
    currency: Currency = Field(description="币种代码；人民币=CNY")
    buyer: Buyer
    items: List[LineItem] = Field(description="全部明细行，保持原文顺序")
    note: Optional[str] = None

    @property
    def total(self) -> float:  # 业务计算放在 Python 里，不要让 LLM 做算术
        return sum(i.quantity * i.unit_price for i in self.items)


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
    inv = client.chat.completions.create(
        model=MODEL,
        response_model=Invoice,
        max_retries=2,  # 嵌套结构更容易出格式错误，留两次自动重试
        messages=[{"role": "user", "content": f"抽取这张发票的结构化信息：\n{TEXT}"}],
    )
    print(inv.model_dump_json(indent=2))
    print(f"类型检查: issue_date={type(inv.issue_date).__name__}, currency={inv.currency!r}")
    print(f"本地计算合计: {inv.total:.2f} {inv.currency.value}")

    if USE_MOCK:
        schema = CALLS[0]["tools"][0]["function"]["parameters"]
        print("schema 顶层 $defs:", sorted(schema["$defs"]))
        assert {"Address", "Buyer", "Currency", "LineItem"} <= set(schema["$defs"])
        assert inv.issue_date == datetime.date(2026, 3, 15) and inv.currency is Currency.CNY
        assert inv.buyer.address.city == "杭州市" and len(inv.items) == 2
        assert abs(inv.total - 2397.5) < 1e-6
        print("OK: 嵌套模型被展开进 JSON Schema，字符串被解析成 date / Enum")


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
