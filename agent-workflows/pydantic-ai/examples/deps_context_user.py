"""依赖注入：deps_type + RunContext 读取当前用户资料。"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent, RunContext

from _gallery_runtime import resolve_model


@dataclass
class UserDeps:
    user_id: str
    display_name: str
    plan: str


agent = Agent(
    resolve_model(test_text="你好，米林。你的套餐是 Pro，用户 ID 为 u-42。"),
    deps_type=UserDeps,
    instructions="根据工具返回的用户资料，用中文友好地确认身份与套餐，不要编造字段。",
)


@agent.tool
def lookup_profile(ctx: RunContext[UserDeps]) -> str:
    """返回当前登录用户的资料摘要。"""
    u = ctx.deps
    return f"user_id={u.user_id}; name={u.display_name}; plan={u.plan}"


deps = UserDeps(user_id="u-42", display_name="米林", plan="Pro")
result = agent.run_sync("我是谁？套餐是什么？", deps=deps)
print(result.output)
