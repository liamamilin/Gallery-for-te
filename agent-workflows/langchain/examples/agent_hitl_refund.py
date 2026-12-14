"""退款工具调用前用 HumanInTheLoopMiddleware 等待人工批准。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from _gallery_runtime import apply_ollama_env, chat_model_string

REFUNDS: list[dict[str, Any]] = []


@tool
def refund(order_id: str, amount: int) -> str:
    """执行退款副作用（演示：写入内存账本）。仅在人工批准后才会真正调用。"""
    entry = {"order_id": order_id, "amount": amount}
    REFUNDS.append(entry)
    return f"refunded order={order_id} amount={amount}"


def _interrupt_payload(paused: Any) -> Any:
    if hasattr(paused, "interrupts") and paused.interrupts:
        return paused.interrupts[0].value
    items = paused.get("__interrupt__") if isinstance(paused, dict) else None
    if not items:
        return None
    first = items[0]
    return getattr(first, "value", first)


def main() -> None:
    apply_ollama_env()
    REFUNDS.clear()

    agent = create_agent(
        model=chat_model_string(),
        tools=[refund],
        system_prompt=(
            "你是退款助手。"
            "用户要求退款时必须调用 refund 工具，"
            "order_id 与 amount 从用户消息提取；"
            "不要在未调用工具时声称已退款。"
        ),
        middleware=[
            HumanInTheLoopMiddleware(
                interrupt_on={
                    "refund": {"allowed_decisions": ["approve", "reject"]},
                },
                description_prefix="退款工具待审批",
            )
        ],
        checkpointer=InMemorySaver(),
    )

    cfg = {"configurable": {"thread_id": "hitl-refund-demo"}}

    paused = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "请给订单 A100 退款 500 元。",
                }
            ]
        },
        cfg,
    )
    payload = _interrupt_payload(paused)
    print("paused_payload", payload)
    print("refunds_before_approve", list(REFUNDS))

    if payload is None:
        print("ERROR: expected HITL interrupt before refund tool ran")
        print("final_messages_tail", paused.get("messages", [])[-2:])
        raise SystemExit(1)

    final = agent.invoke(
        Command(resume={"decisions": [{"type": "approve"}]}),
        cfg,
    )
    print("refunds_after_approve", list(REFUNDS))
    print("final", final["messages"][-1].content)


if __name__ == "__main__":
    main()
