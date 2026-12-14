"""用 OpenAI 兼容端点（Ollama /v1）接入本地模型。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task

from _gallery_llm import openai_compat_llm

llm = openai_compat_llm(temperature=0.2)

agent = Agent(
    role="本地模型探针",
    goal="确认模型能返回简短中文，并复述所用接入方式",
    backstory="你做基础设施冒烟测试，回答极短。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

task = Task(
    description=(
        "只用一句中文回答：你是否在线？并在句末加上标记 [OLLAMA-COMPAT]。"
    ),
    expected_output="一句中文并以 [OLLAMA-COMPAT] 结尾。",
    agent=agent,
)

crew = Crew(agents=[agent], tasks=[task], verbose=False)
result = crew.kickoff()
text = result.raw if hasattr(result, "raw") else str(result)
print(text)
print("llm.model=", getattr(llm, "model", None))
print("llm.base_url=", getattr(llm, "base_url", None) or getattr(llm, "api_base", None))
