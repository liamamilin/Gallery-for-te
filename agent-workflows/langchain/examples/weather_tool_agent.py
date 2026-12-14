"""创建会调用本地天气工具的 Agent。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent

from _gallery_runtime import apply_ollama_env, chat_model_string


def get_weather(city: str) -> str:
    """查询指定城市的天气（本地演示工具，返回固定晴天文案）。"""
    return f"It's always sunny in {city}!"


apply_ollama_env()

agent = create_agent(
    model=chat_model_string(),
    tools=[get_weather],
    system_prompt=(
        "You are a helpful assistant. "
        "For weather questions, always call get_weather with the city name, "
        "then answer in Chinese using the tool result."
    ),
)

result = agent.invoke(
    {
        "messages": [
            {"role": "user", "content": "What's the weather in San Francisco?"}
        ]
    }
)
print(result["messages"][-1].content)
