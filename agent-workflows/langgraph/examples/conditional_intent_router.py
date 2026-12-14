"""conditional-intent-router — 按关键字意图路由到 FAQ 或人工工单。

无 LLM：含「政策」→ FAQ；否则 → ticket。打印两路结果。
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph


class TicketState(TypedDict):
    text: str
    result: str


def route_intent(state: TicketState) -> Literal["faq", "ticket"]:
    return "faq" if "政策" in state["text"] else "ticket"


def faq_node(state: TicketState) -> dict:
    return {"result": "FAQ: 签收后 30 天可退货"}


def ticket_node(state: TicketState) -> dict:
    return {"result": "TICKET: 已创建人工工单"}


def build_graph():
    g = StateGraph(TicketState)
    g.add_node("faq", faq_node)
    g.add_node("ticket", ticket_node)
    g.add_conditional_edges(
        START,
        route_intent,
        {"faq": "faq", "ticket": "ticket"},
    )
    g.add_edge("faq", END)
    g.add_edge("ticket", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    faq_out = app.invoke({"text": "退货政策是什么？", "result": ""})
    ticket_out = app.invoke({"text": "我要投诉", "result": ""})
    print(faq_out["result"])
    print(ticket_out["result"])


if __name__ == "__main__":
    main()
