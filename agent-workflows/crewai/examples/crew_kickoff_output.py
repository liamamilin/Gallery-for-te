"""演示 crew.kickoff() 返回值：raw / tasks_output / token_usage。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.2)

agent = Agent(
    role="标语写手",
    goal="写出一句 16 字以内的中文产品标语",
    backstory="你写标语短促有力，不使用感叹号堆叠。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

task = Task(
    description="为「可折叠电动自行车」写一句中文标语，不超过 16 字。",
    expected_output="一行中文标语。",
    agent=agent,
)

crew = Crew(agents=[agent], tasks=[task], verbose=False)
result = crew.kickoff()

print("type:", type(result).__name__)
print("raw:", getattr(result, "raw", result))
tasks_output = getattr(result, "tasks_output", None)
if tasks_output:
    print("tasks_output_count:", len(tasks_output))
    print("first_task_raw:", tasks_output[0].raw)
token_usage = getattr(result, "token_usage", None)
print("token_usage:", token_usage)
