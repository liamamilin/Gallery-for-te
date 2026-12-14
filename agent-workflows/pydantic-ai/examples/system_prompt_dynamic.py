"""动态 system prompt：@agent.system_prompt 读取 deps 注入称呼。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent, RunContext

from _gallery_runtime import resolve_model

agent = Agent(
    resolve_model(test_text="小明，今天是周五，适合收尾本周任务。"),
    deps_type=str,
    system_prompt="始终用中文回复，语气轻松。",
)


@agent.system_prompt
def add_customer_name(ctx: RunContext[str]) -> str:
    return f"顾客的名字是 {ctx.deps}，回复时请直接称呼对方。"


@agent.system_prompt
def add_weekday() -> str:
    return "今天是周五，可以在结尾顺带提醒对方轻松收工。"


result = agent.run_sync("给我一句鼓励。", deps="小明")
print(result.output)
