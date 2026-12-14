"""同一 Agent 挂载天气与订单两个工具，按问题择一调用。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent

from _gallery_runtime import apply_ollama_env, chat_model_string


def get_weather(city: str) -> str:
    """查询指定城市的天气（本地演示工具）。"""
    return f"It's always sunny in {city}!"


def find_order(order_id: str) -> str:
    """按订单号查询订单状态。"""
    catalog = {"A100": "shipped", "B200": "pending"}
    status = catalog.get(order_id, "not found")
    return f"Order {order_id} is {status}."


apply_ollama_env()

agent = create_agent(
    model=chat_model_string(),
    tools=[get_weather, find_order],
    system_prompt=(
        "Use tools when needed. "
        "Prefer find_order for order questions and get_weather for weather. "
        "Answer briefly in Chinese after the tool returns."
    ),
)

# 演示 1：订单问题应走 find_order
order_result = agent.invoke(
    {"messages": [{"role": "user", "content": "What is the status of order A100?"}]}
)
print("=== order ===")
print(order_result["messages"][-1].content)

# 演示 2：天气问题应走 get_weather
weather_result = agent.invoke(
    {"messages": [{"role": "user", "content": "What's the weather in Tokyo?"}]}
)
print("=== weather ===")
print(weather_result["messages"][-1].content)
