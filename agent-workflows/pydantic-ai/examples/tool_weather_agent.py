"""单工具天气 Agent：@agent.tool 查固定城市天气。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent, RunContext

from _gallery_runtime import resolve_model

WEATHER = {
    "北京": "晴，12°C，东北风 2 级",
    "上海": "多云，18°C，东南风 3 级",
    "深圳": "小雨，24°C，南风 2 级",
}

agent = Agent(
    resolve_model(),
    instructions="你是天气助手。必须调用 get_weather 工具查询，再用中文一句话汇报结果。",
)


@agent.tool
def get_weather(ctx: RunContext[None], city: str) -> str:
    """查询城市当前天气摘要。

    Args:
        city: 中文城市名，如 北京 / 上海 / 深圳。
    """
    return WEATHER.get(city, f"暂无 {city} 的天气数据（演示库仅含：{', '.join(WEATHER)}）")


result = agent.run_sync("深圳今天天气怎么样？")
print(result.output)
