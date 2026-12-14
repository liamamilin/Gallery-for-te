"""用 Task.context 显式传递上游输出给下游 Task。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Process, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.2)

extractor = Agent(
    role="要点抽取员",
    goal="从用户句子抽出可核验的事实短语",
    backstory="你只抽取，不扩写，不做评价。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

summarizer = Agent(
    role="一句话总结员",
    goal="把上游要点压缩成一句中文结论",
    backstory="你输出必须引用上游要点中的实体，禁止另起炉灶。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

source = "小明每周三晚上在社区图书馆义务辅导小学生数学，已经坚持了两年。"

extract_task = Task(
    description=f"从下列句子抽取 3 个关键事实短语：\n{source}",
    expected_output="三行事实短语。",
    agent=extractor,
)

summary_task = Task(
    description=(
        "阅读 context 中的事实短语，写一句中文总结。"
        "必须包含「小明」「图书馆」「数学」三个词。"
    ),
    expected_output="一句完整中文。",
    agent=summarizer,
    context=[extract_task],
)

crew = Crew(
    agents=[extractor, summarizer],
    tasks=[extract_task, summary_task],
    process=Process.sequential,
    verbose=False,
)

result = crew.kickoff()
print("UPSTREAM:", extract_task.output.raw if extract_task.output else "(empty)")
print("FINAL:", result.raw if hasattr(result, "raw") else result)
