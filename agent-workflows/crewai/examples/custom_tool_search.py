"""自定义 @tool / BaseTool，让 Agent 查询本地假搜索索引。"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Type

from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task
from crewai.tools import BaseTool, tool

from _gallery_llm import gallery_llm

CATALOG = {
    "退货": "订单完成后 7 日内可退货，需保留吊牌。",
    "运费": "满 99 元包邮，偏远地区除外。",
    "发票": "可在订单详情页申请电子发票。",
}


@tool("keyword_lookup")
def keyword_lookup(keyword: str) -> str:
    """在本地客服知识表中按关键词查找说明。keyword 例如：退货、运费、发票。"""
    key = keyword.strip()
    for k, v in CATALOG.items():
        if k in key or key in k:
            return f"{k}: {v}"
    return "未找到匹配条目。可用关键词：退货、运费、发票。"


class CatalogInput(BaseModel):
    keyword: str = Field(..., description="要查询的关键词")


class CatalogBaseTool(BaseTool):
    name: str = "catalog_base_tool"
    description: str = "BaseTool 版本地目录查询，输入关键词返回政策说明。"
    args_schema: Type[BaseModel] = CatalogInput

    def _run(self, keyword: str) -> str:
        return keyword_lookup.run(keyword=keyword)


# 直接调用 BaseTool（不经过 Agent），证明子类可独立使用
base_tool = CatalogBaseTool()
print("BASE_TOOL_DIRECT:", base_tool.run(keyword="运费"))

llm = gallery_llm(temperature=0.2)

agent = Agent(
    role="客服检索员",
    goal="必须调用工具查询后再回答用户政策问题",
    backstory="你不凭记忆编造政策，总是先查工具。查到结果后立刻给出最终答案，不要反复调用。",
    llm=llm,
    tools=[keyword_lookup],
    verbose=False,
    allow_delegation=False,
    max_iter=4,
)

task = Task(
    description=(
        "用户问：退货期限是多久？"
        "请调用工具 keyword_lookup，参数 keyword=退货，"
        "然后只用一句中文复述工具返回的期限，不要再调用工具。"
    ),
    expected_output="一句包含天数或期限的中文答复。",
    agent=agent,
)

crew = Crew(agents=[agent], tasks=[task], verbose=False)
result = crew.kickoff()
print(result.raw if hasattr(result, "raw") else result)
