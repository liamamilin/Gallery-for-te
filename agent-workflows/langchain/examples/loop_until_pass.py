"""loop-until-pass — 生成→评审有限循环，直到通过或达 max_attempts。

规则版质量门：草稿须含「完成」且长度≥8；每次 generate 追加改进片段。
保证不无限循环。
"""

from __future__ import annotations

from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

MAX_ATTEMPTS = 4


class LoopState(TypedDict):
    draft: str
    attempts: int
    passed: bool
    critique: str


def generate(state: LoopState) -> dict:
    attempts = int(state.get("attempts") or 0) + 1
    draft = state.get("draft") or ""
    # 每次追加一点内容，模拟「改进」；第 3 次起带上「完成」以满足质量门
    if attempts >= 3:
        piece = "完成"
    else:
        piece = f"草稿{attempts}"
    return {"draft": draft + piece, "attempts": attempts, "passed": False}


def evaluate(state: LoopState) -> dict:
    draft = state.get("draft") or ""
    attempts = int(state.get("attempts") or 0)
    ok = ("完成" in draft) and (len(draft) >= 8)
    if ok:
        return {"passed": True, "critique": "pass"}
    if attempts >= MAX_ATTEMPTS:
        return {"passed": False, "critique": "max_attempts"}
    return {"passed": False, "critique": "need_more"}


def route_after_eval(state: LoopState) -> Literal["generate", "__end__"]:
    if state.get("passed") or int(state.get("attempts") or 0) >= MAX_ATTEMPTS:
        return "__end__"
    return "generate"


def build_graph():
    g = StateGraph(LoopState)
    g.add_node("generate", generate)
    g.add_node("evaluate", evaluate)
    g.add_edge(START, "generate")
    g.add_edge("generate", "evaluate")
    g.add_conditional_edges(
        "evaluate",
        route_after_eval,
        {"generate": "generate", "__end__": END},
    )
    return g.compile()


def main() -> None:
    app = build_graph()
    out = app.invoke(
        {"draft": "", "attempts": 0, "passed": False, "critique": ""}
    )
    print(f"draft={out['draft']}")
    print(f"attempts={out['attempts']}")
    print(f"passed={out['passed']}")
    print(f"critique={out['critique']}")


if __name__ == "__main__":
    main()
