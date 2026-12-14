"""ReAct + 本地工具：查库存后回答。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm(max_tokens=1500)

INVENTORY = {
    "笔记本支架": 12,
    "机械键盘": 3,
    "无线鼠标": 0,
}


def lookup_stock(item_name: str) -> str:
    """查询商品当前库存数量。item_name 为商品中文名。"""
    qty = INVENTORY.get(item_name.strip())
    if qty is None:
        return f"未找到商品「{item_name}」"
    return f"{item_name} 库存 {qty} 件"


class StockQA(dspy.Signature):
    """根据工具查询结果，用中文回答库存问题。"""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="简洁中文答案")


agent = dspy.ReAct(StockQA, tools=[lookup_stock], max_iters=5)
question = "机械键盘还有货吗？还剩几件？"
pred = agent(question=question)
print("question:", question)
print("answer:", pred.answer)
if hasattr(pred, "trajectory"):
    print("trajectory_keys:", list(pred.trajectory.keys()) if isinstance(pred.trajectory, dict) else type(pred.trajectory))
