"""command-route-update — 节点内 Command(update, goto) 同时改状态并路由。

classify 一次 return 写入 label 并跳转到对应处理节点；
故意不用 add_conditional_edges，避免与 Command 混用。
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class TicketState(TypedDict):
    text: str
    label: str
    result: str


def classify(state: TicketState) -> Command[Literal["handle_urgent", "handle_normal"]]:
    text = state.get("text") or ""
    if "紧急" in text or "urgent" in text.lower():
        return Command(update={"label": "urgent"}, goto="handle_urgent")
    return Command(update={"label": "normal"}, goto="handle_normal")


def handle_urgent(state: TicketState) -> dict:
    return {"result": f"{state['label']}|P0|已加急"}


def handle_normal(state: TicketState) -> dict:
    return {"result": f"{state['label']}|P2|已入队"}


def build_graph():
    g = StateGraph(TicketState)
    g.add_node("classify", classify)
    g.add_node("handle_urgent", handle_urgent)
    g.add_node("handle_normal", handle_normal)
    g.add_edge(START, "classify")
    # classify 只靠 Command.goto；不要再挂条件边
    g.add_edge("handle_urgent", END)
    g.add_edge("handle_normal", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    urgent = app.invoke({"text": "紧急：生产宕机", "label": "", "result": ""})
    normal = app.invoke({"text": "想改个收货地址", "label": "", "result": ""})
    print(urgent["result"])
    print(normal["result"])


if __name__ == "__main__":
    main()
