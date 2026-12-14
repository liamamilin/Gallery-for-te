"""自然语言问订单：create_agent + SQLite 只读工具完整循环。"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain.tools import tool

from _gallery_runtime import apply_ollama_env, chat_model_string

FIXTURE_SQL = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "agent-sqlite-orders"
    / "seed.sql"
)

# ToolNode 可能在线程池执行工具；内存连接需允许跨线程只读访问
conn = sqlite3.connect(":memory:", check_same_thread=False)
conn.row_factory = sqlite3.Row
conn.executescript(FIXTURE_SQL.read_text(encoding="utf-8"))
conn.commit()


@tool
def find_order_by_id(order_id: str) -> str:
    """按订单号参数化查询订单行（只读）。"""
    rows = conn.execute(
        "SELECT order_id, customer, sku, qty, status FROM orders WHERE order_id = ?",
        (order_id.strip().upper(),),
    ).fetchall()
    if not rows:
        return f"未找到订单 {order_id}"
    return "; ".join(
        f"order_id={r['order_id']} customer={r['customer']} "
        f"sku={r['sku']} qty={r['qty']} status={r['status']}"
        for r in rows
    )


@tool
def find_orders_by_customer(customer: str) -> str:
    """按客户姓名参数化查询其全部订单（只读）。"""
    rows = conn.execute(
        "SELECT order_id, customer, sku, qty, status FROM orders WHERE customer = ?",
        (customer.strip(),),
    ).fetchall()
    if not rows:
        return f"未找到客户 {customer} 的订单"
    return "; ".join(
        f"order_id={r['order_id']} customer={r['customer']} "
        f"sku={r['sku']} qty={r['qty']} status={r['status']}"
        for r in rows
    )


def main() -> None:
    apply_ollama_env()
    agent = create_agent(
        model=chat_model_string(),
        tools=[find_order_by_id, find_orders_by_customer],
        system_prompt=(
            "你是订单查询助手。"
            "必须使用工具查询 SQLite 订单表，禁止编造。"
            "最终用简洁中文回答，并点明命中的 order_id 与 status。"
        ),
    )

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "林沫有哪些订单？各自状态是什么？",
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
