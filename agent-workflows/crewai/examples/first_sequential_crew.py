"""两 Agent 顺序协作写短文（Process.sequential）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Process, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.4)

researcher = Agent(
    role="素材研究员",
    goal="用两三句中文列出与主题相关的关键事实或角度",
    backstory="你擅长把复杂主题压缩成清晰要点，从不编造出处编号。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

writer = Agent(
    role="短文作者",
    goal="根据素材写出 120 字以内的中文短文",
    backstory="你写短文时先给结论，再补一两句展开，语言朴素。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

topic = "城市骑行通勤"

research_task = Task(
    description=f"针对主题「{topic}」，列出 3 个可写进短文的要点。",
    expected_output="三行中文要点，每行一句。",
    agent=researcher,
)

write_task = Task(
    description=(
        f"根据上游要点，写一篇关于「{topic}」的中文短文，不超过 120 字。"
        "不要列 bullet，输出完整段落。"
    ),
    expected_output="一段不超过 120 字的中文短文。",
    agent=writer,
    context=[research_task],
)

crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
    verbose=False,
)

result = crew.kickoff()
print(result.raw if hasattr(result, "raw") else result)
