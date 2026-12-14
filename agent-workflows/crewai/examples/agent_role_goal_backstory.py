"""完整设定 Agent 的 role / goal / backstory 并执行单任务。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.3)

chef = Agent(
    role="家常菜顾问",
    goal="根据现有食材给出一道可在 20 分钟内完成的菜名与步骤",
    backstory=(
        "你在社区食堂带教十年，说话直接。"
        "你只会推荐普通人厨房能做的菜，拒绝花哨摆盘。"
    ),
    llm=llm,
    verbose=False,
    allow_delegation=False,
    max_iter=5,
)

task = Task(
    description=(
        "现有食材：鸡蛋、西红柿、葱。请推荐一道菜，"
        "输出格式：菜名一行，然后 3 步简短步骤。"
    ),
    expected_output="菜名 + 三步中文步骤。",
    agent=chef,
)

crew = Crew(agents=[chef], tasks=[task], verbose=False)
result = crew.kickoff()
print("ROLE:", chef.role)
print("GOAL:", chef.goal)
print("BACKSTORY:", chef.backstory)
print("---OUTPUT---")
print(result.raw if hasattr(result, "raw") else result)
