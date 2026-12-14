"""多 Agent 委派：父 Agent 通过工具调用子 Agent 生成候选，再挑选一条。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent, RunContext, UsageLimits

from _gallery_runtime import resolve_model, use_test_model

model = resolve_model(test_text="为什么程序员喜欢黑暗？因为光会吸引 bug。")

# 子 Agent 用纯文本更稳（本地小模型对 list[str] 结构化输出常失败）
joke_generation_agent = Agent(
    model,
    name="joke_generation_agent",
    instructions="只输出中文冷笑话正文，每行一条，不要编号，不要解释。",
)

joke_selection_agent = Agent(
    model,
    name="joke_selection_agent",
    instructions=(
        "使用 joke_factory 生成若干笑话，然后只返回你认为最好的一条中文笑话，"
        "不要解释挑选理由。"
    ),
)


@joke_selection_agent.tool
async def joke_factory(ctx: RunContext[None], count: int = 3) -> list[str]:
    """调用子 Agent 生成 count 条笑话候选。"""
    n = max(1, min(count, 5))
    if use_test_model():
        return [f"候选笑话 {i + 1}：键盘进水了，因为它哭了。" for i in range(n)]
    r = await joke_generation_agent.run(
        f"请生成 {n} 条中文冷笑话，每行一条。",
        usage=ctx.usage,
    )
    lines = [ln.strip("-•* \t") for ln in str(r.output).splitlines() if ln.strip()]
    return lines[:n] or [str(r.output).strip()]


result = joke_selection_agent.run_sync(
    "讲个笑话。",
    usage_limits=UsageLimits(request_limit=8),
)
print(result.output)
