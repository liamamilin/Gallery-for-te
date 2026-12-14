"""parallel-fan-out-join — StateGraph 固定多出边并行再 join。

START 同时连 stock 与 delivery；二者汇入 join。禁止用 RunnableParallel 冒充。
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class CheckState(TypedDict, total=False):
    stock: int
    days: int
    stock_note: str
    shipping_note: str
    summary: str


def check_stock(state: CheckState) -> dict:
    return {"stock_note": "缺货" if state.get("stock", 0) == 0 else "有货"}


def check_delivery(state: CheckState) -> dict:
    days = state.get("days", 0)
    return {"shipping_note": "配送较慢" if days > 5 else "配送正常"}


def join_notes(state: CheckState) -> dict:
    return {
        "summary": f"{state.get('stock_note', '')}；{state.get('shipping_note', '')}"
    }


def build_graph():
    g = StateGraph(CheckState)
    g.add_node("stock", check_stock)
    g.add_node("delivery", check_delivery)
    g.add_node("join", join_notes)
    # 同一 super-step：START 多出边 → 并行；再多入边 join
    g.add_edge(START, "stock")
    g.add_edge(START, "delivery")
    g.add_edge(["stock", "delivery"], "join")
    g.add_edge("join", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    out = app.invoke({"stock": 0, "days": 7})
    print(out["summary"])


if __name__ == "__main__":
    main()
