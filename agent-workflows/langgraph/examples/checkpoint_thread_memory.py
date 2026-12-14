"""checkpoint-thread-memory — InMemorySaver 同 thread 多轮累加。

无 LLM：同一 thread_id 两次 invoke，第二次读到第一次写入的 notes。
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph


class MemoryState(TypedDict):
    turn: str
    notes: Annotated[list[str], operator.add]
    reply: str


def remember(state: MemoryState) -> dict:
    turn = (state.get("turn") or "").strip()
    notes = list(state.get("notes") or [])
    if turn.startswith("记住:"):
        fact = turn.split(":", 1)[1].strip()
        return {"notes": [fact], "reply": f"已记住:{fact}"}
    if "回忆" in turn:
        joined = "；".join(notes) if notes else "(空)"
        return {"notes": [], "reply": f"回忆:{joined}"}
    return {"notes": [], "reply": f"回声:{turn}"}


def build_graph():
    g = StateGraph(MemoryState)
    g.add_node("remember", remember)
    g.add_edge(START, "remember")
    g.add_edge("remember", END)
    return g.compile(checkpointer=InMemorySaver())


def main() -> None:
    app = build_graph()
    cfg = {"configurable": {"thread_id": "mem-demo-1"}}

    first = app.invoke({"turn": "记住:用户叫林沫", "notes": [], "reply": ""}, cfg)
    print(first["reply"])

    second = app.invoke({"turn": "请回忆", "notes": [], "reply": ""}, cfg)
    print(second["reply"])
    print(f"notes={second['notes']}")


if __name__ == "__main__":
    main()
