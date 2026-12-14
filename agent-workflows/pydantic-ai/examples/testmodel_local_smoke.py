"""确定性本地验证：TestModel 跑通工具 + 文本输出，不发起真实 LLM 请求。"""

from __future__ import annotations

from pydantic_ai import Agent, RunContext, models
from pydantic_ai.models.test import TestModel

models.ALLOW_MODEL_REQUESTS = False

agent = Agent(
    TestModel(custom_output_text="工具已调用，结果已汇总。"),
    instructions="调用 echo_upper，再用中文确认。",
)


@agent.tool
def echo_upper(ctx: RunContext[None], text: str) -> str:
    """把输入转为大写后返回。"""
    return text.upper()


result = agent.run_sync("请处理 hello")
print("output:", result.output)
print("ALLOW_MODEL_REQUESTS:", models.ALLOW_MODEL_REQUESTS)
