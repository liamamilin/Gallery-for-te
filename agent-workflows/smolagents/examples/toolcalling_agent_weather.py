"""ToolCallingAgent + 本地自定义天气工具（无外网）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import ToolCallingAgent, tool

from _gallery_runtime import make_openai_model

# 确定性假数据，避免依赖真实天气 API
_WEATHER = {
    "beijing": {"city": "Beijing", "temp_c": 18, "condition": "晴"},
    "shanghai": {"city": "Shanghai", "temp_c": 22, "condition": "多云"},
    "paris": {"city": "Paris", "temp_c": 14, "condition": "小雨"},
}


@tool
def get_weather(city: str) -> str:
    """返回指定城市的当前天气摘要（本地演示数据）。

    Args:
        city: 城市英文名，例如 Beijing / Shanghai / Paris。
    """
    key = city.strip().lower()
    hit = _WEATHER.get(key)
    if not hit:
        return f"未知城市: {city}。可用: Beijing, Shanghai, Paris"
    return f"{hit['city']}: {hit['temp_c']}°C, {hit['condition']}"


def main() -> None:
    model = make_openai_model()
    agent = ToolCallingAgent(
        tools=[get_weather],
        model=model,
        max_steps=6,
        verbosity_level=1,
    )
    task = "用工具查询 Shanghai 的天气，并用一句中文总结。"
    result = agent.run(task)
    print("=== RESULT ===")
    print(result)


if __name__ == "__main__":
    main()
