"""map-reduce-send — StateGraph Send 动态 fan-out + reducer 合并。

对主题列表每个元素 Send 一个 worker；Annotated[..., operator.add] 合并 jokes；
汇聚节点选出 best_joke。无 LLM：查表 mock。
"""

from __future__ import annotations

import operator
from typing import Annotated, TypedDict

from langgraph.graph import END, START, StateGraph
from langgraph.types import Send

# 确定性「笑话」查表，避免外部 Key
JOKE_TABLE = {
    "猫": "猫为什么上网？因为抓包。",
    "狗": "狗写代码总过不了 review：太爱咬人。",
    "鱼": "鱼学游泳？它说：我已经在生产环境了。",
}


class OverallState(TypedDict):
    topics: list[str]
    jokes: Annotated[list[str], operator.add]
    best_joke: str


class WorkerState(TypedDict):
    topic: str


def continue_to_workers(state: OverallState) -> list[Send]:
    """运行时按 topics 长度动态 fan-out。"""
    return [Send("generate_joke", {"topic": t}) for t in state["topics"]]


def generate_joke(state: WorkerState) -> dict:
    topic = state["topic"]
    joke = JOKE_TABLE.get(topic, f"（占位）关于{topic}的一句冷笑话。")
    return {"jokes": [joke]}


def pick_best(state: OverallState) -> dict:
    jokes = state.get("jokes") or []
    # 规则选优：取最短（演示用；生产可换评分模型）
    best = min(jokes, key=len) if jokes else ""
    return {"best_joke": best}


def build_graph():
    g = StateGraph(OverallState)
    g.add_node("generate_joke", generate_joke)
    g.add_node("pick_best", pick_best)
    # 条件边返回 Send 列表；勿再给 generate_joke 加静态多出边
    g.add_conditional_edges(START, continue_to_workers, ["generate_joke"])
    g.add_edge("generate_joke", "pick_best")
    g.add_edge("pick_best", END)
    return g.compile()


def main() -> None:
    app = build_graph()
    topics = ["猫", "狗", "鱼"]
    out = app.invoke({"topics": topics, "jokes": [], "best_joke": ""})
    print(f"jokes_len={len(out['jokes'])}")
    for j in out["jokes"]:
        print(f"- {j}")
    print(f"best_joke={out['best_joke']}")


if __name__ == "__main__":
    main()
