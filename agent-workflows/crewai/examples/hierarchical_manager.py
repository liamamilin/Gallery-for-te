"""Process.hierarchical：由 Manager LLM 委派工人 Agent。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Process, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.3)

analyst = Agent(
    role="数据简述员",
    goal="把数字现象说成一句人话",
    backstory="你解释指标时避免行话。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

editor = Agent(
    role="标题编辑",
    goal="把简述改成 12 字以内中文标题",
    backstory="你做资讯标题，强调可读性。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

# hierarchical 下 tasks 可不强制 agent；manager 负责委派
brief_task = Task(
    description="用户数据：本周活跃用户 1200，环比 +15%。请用一句中文说明这意味着什么。",
    expected_output="一句中文说明。",
)

title_task = Task(
    description="根据上一任务输出，写一个不超过 12 个汉字的标题。",
    expected_output="一行中文标题。",
    context=[brief_task],
)

crew = Crew(
    agents=[analyst, editor],
    tasks=[brief_task, title_task],
    process=Process.hierarchical,
    manager_llm=llm,
    verbose=False,
)

result = crew.kickoff()
print(result.raw if hasattr(result, "raw") else result)
