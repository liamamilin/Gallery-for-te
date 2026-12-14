"""多步工具链：查表 → 过滤 → 汇总，展示 ReAct 多步记忆。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent, tool

from _gallery_runtime import make_openai_model

ORDERS = [
    {"id": "A1", "city": "Shanghai", "amount": 120},
    {"id": "A2", "city": "Beijing", "amount": 80},
    {"id": "A3", "city": "Shanghai", "amount": 45},
    {"id": "A4", "city": "Paris", "amount": 200},
    {"id": "A5", "city": "Shanghai", "amount": 60},
]


@tool
def list_orders() -> str:
    """列出全部订单（id, city, amount）。无参数。"""
    lines = [f"{o['id']}|{o['city']}|{o['amount']}" for o in ORDERS]
    return "\n".join(lines)


@tool
def sum_amounts(order_ids: str) -> str:
    """对给定订单 id 列表求和。

    Args:
        order_ids: 逗号分隔的订单 id，例如 A1,A3,A5。
    """
    wanted = {x.strip().upper() for x in order_ids.split(",") if x.strip()}
    total = sum(o["amount"] for o in ORDERS if o["id"] in wanted)
    return f"ids={sorted(wanted)} total={total}"


def main() -> None:
    model = make_openai_model()
    agent = CodeAgent(
        tools=[list_orders, sum_amounts],
        model=model,
        max_steps=10,
        verbosity_level=1,
    )
    task = (
        "1) 调用 list_orders 拿到全部订单；"
        "2) 找出 city=Shanghai 的订单；"
        "3) 调用 sum_amounts 对它们求和；"
        "4) 用中文给出上海订单 id 列表与总金额。"
    )
    result = agent.run(task)
    print("=== RESULT ===")
    print(result)
    print("=== SUCCINCT STEPS ===")
    for i, step in enumerate(agent.memory.get_succinct_steps()):
        print(f"step[{i}]: {type(step).__name__} keys={list(step.keys()) if isinstance(step, dict) else step}")


if __name__ == "__main__":
    main()
