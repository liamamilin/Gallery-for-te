"""tool-node-weather — ToolNode 工具循环（规则决策节点，非真实 LLM）。

决策节点按用户文本发出 tool_calls；ToolNode 执行 get_weather；
再经条件边回到决策或结束。诚实标注：模型节点为规则 Mock。
"""

from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气（演示用确定性查表）。"""
    table = {
        "北京": "晴，15°C",
        "上海": "多云，18°C",
        "深圳": "小雨，24°C",
    }
    key = city.strip()
    return table.get(key, f"{key}: 暂无数据")


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


tools = [get_weather]
tool_node = ToolNode(tools)


def decide(state: AgentState) -> dict:
    """规则「假模型」：若尚未调用工具且用户提到城市，则发 tool_calls。"""
    messages = state["messages"]
    # 已有 ToolMessage → 给出最终答复
    if any(isinstance(m, ToolMessage) for m in messages):
        last_tool = next(m for m in reversed(messages) if isinstance(m, ToolMessage))
        return {
            "messages": [
                AIMessage(content=f"天气结果：{last_tool.content}")
            ]
        }

    # 从最近 HumanMessage 抽城市
    human = next(
        (m for m in reversed(messages) if isinstance(m, HumanMessage)),
        None,
    )
    text = (human.content if human else "") or ""
    city = None
    for name in ("北京", "上海", "深圳"):
        if name in text:
            city = name
            break
    if city is None:
        return {"messages": [AIMessage(content="请说明城市名（北京/上海/深圳）")]}

    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "get_weather",
                        "args": {"city": city},
                        "id": "call_weather_1",
                        "type": "tool_call",
                    }
                ],
            )
        ]
    }


def route_after_decide(state: AgentState) -> Literal["tools", "__end__"]:
    last = state["messages"][-1]
    if isinstance(last, AIMessage) and last.tool_calls:
        return "tools"
    return "__end__"


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("decide", decide)
    g.add_node("tools", tool_node)
    g.add_edge(START, "decide")
    g.add_conditional_edges(
        "decide",
        route_after_decide,
        {"tools": "tools", "__end__": END},
    )
    g.add_edge("tools", "decide")
    return g.compile()


def main() -> None:
    app = build_graph()
    out = app.invoke(
        {"messages": [HumanMessage(content="帮我查一下北京的天气")]}
    )
    last = out["messages"][-1]
    print(getattr(last, "content", last))
    # 打印工具中间结果便于核对
    for m in out["messages"]:
        if isinstance(m, ToolMessage):
            print(f"tool:{m.name}={m.content}")


if __name__ == "__main__":
    main()
