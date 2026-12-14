"""多工具 Agent：订单查询 + 运费估算。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent, RunContext

from _gallery_runtime import resolve_model

ORDERS = {
    "ORD-1001": {"status": "已发货", "city": "杭州", "weight_kg": 1.2},
    "ORD-1002": {"status": "备货中", "city": "成都", "weight_kg": 0.4},
}

SHIP_RATES = {"杭州": 8.0, "成都": 12.0, "默认": 15.0}

agent = Agent(
    resolve_model(),
    instructions=(
        "你是电商助手。先用 get_order 查订单，必要时再用 estimate_shipping 估运费；"
        "最后用中文汇总状态与运费。"
    ),
)


@agent.tool
def get_order(ctx: RunContext[None], order_id: str) -> str:
    """按订单号查询状态与收货城市、重量。"""
    row = ORDERS.get(order_id)
    if not row:
        return f"未找到订单 {order_id}"
    return f"order_id={order_id}; status={row['status']}; city={row['city']}; weight_kg={row['weight_kg']}"


@agent.tool
def estimate_shipping(ctx: RunContext[None], city: str, weight_kg: float) -> str:
    """按城市与重量估算运费（演示公式）。"""
    base = SHIP_RATES.get(city, SHIP_RATES["默认"])
    fee = base + max(0.0, weight_kg - 1.0) * 2.5
    return f"city={city}; fee_cny={fee:.2f}"


result = agent.run_sync("查一下 ORD-1001，并估算运费。")
print(result.output)
