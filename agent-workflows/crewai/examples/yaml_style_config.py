"""用 dict/config 风格集中配置 Agent 与 Task（贴近 JSONC 项目配置思路）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.3)

# 集中配置：实际项目里可从 agents/*.jsonc / crew.jsonc 加载
AGENT_CONFIG = {
    "role": "产品说明写手",
    "goal": "把产品卖点写成不超过 40 字的中文介绍",
    "backstory": "你写电商详情短句，不夸大功效。",
}

TASK_CONFIG = {
    "description": "产品：便携手冲咖啡壶。写一句中文卖点介绍，不超过 40 字。",
    "expected_output": "一句中文介绍。",
}

agent = Agent(
    config=AGENT_CONFIG,
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

task = Task(
    description=TASK_CONFIG["description"],
    expected_output=TASK_CONFIG["expected_output"],
    agent=agent,
)

crew = Crew(agents=[agent], tasks=[task], verbose=False)
result = crew.kickoff()
print("role_from_config:", agent.role)
print(result.raw if hasattr(result, "raw") else result)
