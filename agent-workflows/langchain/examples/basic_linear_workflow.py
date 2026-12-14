"""basic-linear-workflow — 三节点线性订单流水线（无 LLM）。

validate → enrich → summarize，一次 invoke 打印最终 summary。
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class OrderState(TypedDict):
    order_id: int
    raw_tier: str
    valid: bool
    tier: str
    summary: str


def validate(state: OrderState) -> dict:
    oid = state["order_id"]
    ok = isinstance(oid, int) and oid > 0
    return {"valid": ok}


def enrich(state: OrderState) -> dict:
    if not state["valid"]:
        return {"tier": "INVALID"}
    raw = (state.get("raw_tier") or "").strip().upper()
    tier = raw if raw in {"VIP", "STD"} else "STD"
    return {"tier": tier}


def summarize(state: OrderState) -> dict:
    if not state["valid"]:
        return {"summary": f"FAIL|#{state['order_id']}|INVALID"}
    return {"summary": f"OK|#{state['order_id']}|{state['tier']}"}


def build_graph():
    g = StateGraph(OrderState)
    g.add_node("validate", validate)
    g.add_node("enrich", enrich)
    g.add_node("summarize", summarize)
    g.add_edge(START, "validate")
    g.add_edge("validate", "enrich")
    g.add_edge("enrich", "summarize")
    g.add_edge("summarize", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    out = app.invoke(
        {
            "order_id": 42,
            "raw_tier": "vip",
            "valid": False,
            "tier": "",
            "summary": "",
        }
    )
    print(out["summary"])


if __name__ == "__main__":
    main()
