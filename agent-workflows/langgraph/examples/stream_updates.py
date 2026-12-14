"""stream-updates — stream_mode=\"updates\" 逐步打印节点增量。

无 LLM：线性三节点，每个节点完成后打印一次 updates 块。
"""

from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class PipeState(TypedDict):
    value: int
    trace: str


def step_a(state: PipeState) -> dict:
    return {"value": state["value"] + 1, "trace": "A"}


def step_b(state: PipeState) -> dict:
    return {"value": state["value"] * 2, "trace": state["trace"] + "→B"}


def step_c(state: PipeState) -> dict:
    return {"value": state["value"] - 3, "trace": state["trace"] + "→C"}


def build_graph():
    g = StateGraph(PipeState)
    g.add_node("a", step_a)
    g.add_node("b", step_b)
    g.add_node("c", step_c)
    g.add_edge(START, "a")
    g.add_edge("a", "b")
    g.add_edge("b", "c")
    g.add_edge("c", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    print("stream_mode=updates")
    for chunk in app.stream({"value": 5, "trace": ""}, stream_mode="updates"):
        print(chunk)
    final = app.invoke({"value": 5, "trace": ""})
    print(f"final={final}")


if __name__ == "__main__":
    main()
