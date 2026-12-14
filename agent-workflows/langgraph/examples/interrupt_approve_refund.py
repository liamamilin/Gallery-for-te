"""interrupt-approve-refund — interrupt 审批后退款副作用。

第一次 invoke 暂停并暴露 payload；Command(resume="approve") 后执行退款。
"""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt


class RefundState(TypedDict):
    amount: int
    status: str


def ask_approval(state: RefundState) -> dict:
    # 被中断节点 resume 后会从开头重跑；副作用应放在后续节点并保持幂等
    decision = interrupt({"action": "refund", "amount": state["amount"]})
    return {"status": str(decision)}


def execute_refund(state: RefundState) -> dict:
    if state["status"] != "approve":
        return {"status": "rejected"}
    return {"status": f"refunded:{state['amount']}"}


def build_graph():
    g = StateGraph(RefundState)
    g.add_node("ask_approval", ask_approval)
    g.add_node("execute", execute_refund)
    g.add_edge(START, "ask_approval")
    g.add_edge("ask_approval", "execute")
    g.add_edge("execute", END)
    return g.compile(checkpointer=InMemorySaver())


def _interrupt_payload(paused: dict[str, Any]) -> Any:
    items = paused.get("__interrupt__") or []
    if not items:
        return None
    first = items[0]
    return getattr(first, "value", first)


def main() -> None:
    app = build_graph()
    cfg = {"configurable": {"thread_id": "refund-demo-1"}}

    paused = app.invoke({"amount": 500, "status": ""}, cfg)
    payload = _interrupt_payload(paused)
    print("paused_payload", payload)

    final = app.invoke(Command(resume="approve"), cfg)
    print(final)


if __name__ == "__main__":
    main()
