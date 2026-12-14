"""客服 Agent：查单工具 + response_format → structured_response 工单对象。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Literal

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool
from pydantic import BaseModel, Field

from _gallery_runtime import apply_ollama_env, chat_model_string

ORDERS = {
    "A100": {"status": "shipped", "sku": "coffee", "qty": 2},
    "A101": {"status": "pending", "sku": "filter", "qty": 1},
}


@tool
def lookup_order(order_id: str) -> str:
    """按订单号查询本地演示订单的状态与商品。"""
    row = ORDERS.get(order_id.strip().upper())
    if not row:
        return f"未找到订单 {order_id}"
    return (
        f"order_id={order_id.upper()} status={row['status']} "
        f"sku={row['sku']} qty={row['qty']}"
    )


class TicketResult(BaseModel):
    """客服结构化工单结果。"""

    order_id: str = Field(description="订单号，如 A100")
    status: Literal["shipped", "pending", "delivered", "unknown"] = Field(
        description="订单状态；查不到时用 unknown"
    )
    summary: str = Field(description="一两句中文结论，面向客服同事")


def main() -> None:
    apply_ollama_env()
    agent = create_agent(
        model=chat_model_string(),
        tools=[lookup_order],
        system_prompt=(
            "你是客服工单助手。"
            "用户提到订单号时必须先调用 lookup_order，"
            "再通过结构化输出工具返回 TicketResult。"
            "不要编造工具未返回的事实。"
        ),
        response_format=ToolStrategy(TicketResult),
    )

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请查一下订单 A100 的状态，并生成工单对象。",
                }
            ]
        }
    )
    structured = result.get("structured_response")
    print(repr(structured))
    if structured is not None:
        print(structured.model_dump_json(ensure_ascii=False))


if __name__ == "__main__":
    main()
