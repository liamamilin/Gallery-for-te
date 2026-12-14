"""结构化输出：从客服文本抽出工单字段（output_type=Pydantic 模型）。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic import BaseModel, Field
from pydantic_ai import Agent

from _gallery_runtime import resolve_model, use_test_model


class SupportTicket(BaseModel):
    category: Literal["billing", "technical", "account", "other"]
    priority: Literal["low", "medium", "high"]
    summary: str = Field(description="一句话中文摘要")
    order_id: str | None = Field(default=None, description="若提到订单号则抽出")


agent = Agent(
    resolve_model(),
    output_type=SupportTicket,
    instructions=(
        "从用户消息提取客服工单字段。category/priority 只能用给定枚举；"
        "summary 用中文；若无订单号则 order_id 为 null。"
    ),
)

TEXT = (
    "订单 ORD-88921 付款成功但一直显示未发货，已经等了三天，请尽快处理，影响很大。"
)

if use_test_model():
    # TestModel 会按 schema 生成占位结构化数据；真实 LLM 才有语义正确字段
    pass

result = agent.run_sync(TEXT)
ticket = result.output
print(ticket.model_dump_json(indent=2, ensure_ascii=False))
