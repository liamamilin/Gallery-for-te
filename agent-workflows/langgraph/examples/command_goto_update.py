"""command-goto-update — 节点返回 Command(goto=…, update=…) 动态路由。

无 LLM：按 score 决定 goto high_path 或 low_path，并写入 tag。
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Command


class ScoreState(TypedDict):
    score: int
    tag: str
    result: str


def triage(state: ScoreState) -> Command[Literal["high_path", "low_path"]]:
    score = int(state.get("score") or 0)
    if score >= 80:
        return Command(goto="high_path", update={"tag": "high"})
    return Command(goto="low_path", update={"tag": "low"})


def high_path(state: ScoreState) -> dict:
    return {"result": f"HIGH|{state['tag']}|{state['score']}"}


def low_path(state: ScoreState) -> dict:
    return {"result": f"LOW|{state['tag']}|{state['score']}"}


def build_graph():
    g = StateGraph(ScoreState)
    g.add_node("triage", triage)
    g.add_node("high_path", high_path)
    g.add_node("low_path", low_path)
    g.add_edge(START, "triage")
    # Command.goto 目标须声明为图中节点；从 triage 出发无静态边
    g.add_edge("high_path", END)
    g.add_edge("low_path", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    hi = app.invoke({"score": 92, "tag": "", "result": ""})
    lo = app.invoke({"score": 40, "tag": "", "result": ""})
    print(hi["result"])
    print(lo["result"])


if __name__ == "__main__":
    main()
