"""启用 Crew(memory=True) 的最小示例；缺 chromadb 时诚实降级。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from crewai import Agent, Crew, Task

from _gallery_llm import gallery_llm

llm = gallery_llm(temperature=0.3)

embedder = {
    "provider": "ollama",
    "config": {
        "model": "nomic-embed-text:latest",
        "url": "http://127.0.0.1:11434",
    },
}

note_taker = Agent(
    role="会议纪要员",
    goal="把用户口头说明整理成两条中文行动项",
    backstory="你只写可执行事项，不写寒暄。",
    llm=llm,
    verbose=False,
    allow_delegation=False,
)

task = Task(
    description=(
        "会议内容：下周一对客户演示；周五前补齐报价单。"
        "请输出两条编号行动项。"
    ),
    expected_output="两条编号中文行动项。",
    agent=note_taker,
)

memory_enabled = True
try:
    crew = Crew(
        agents=[note_taker],
        tasks=[task],
        memory=True,
        embedder=embedder,
        verbose=False,
    )
    # 触发 memory 相关依赖探测：构造后 kickoff 才真正加载 embedder
    result = crew.kickoff()
except ImportError as exc:
    memory_enabled = False
    print("MEMORY_PARTIAL:", exc)
    print("HINT: pip install 'crewai[chromadb]' 后可启用完整 memory。")
    crew = Crew(
        agents=[note_taker],
        tasks=[task],
        memory=False,
        verbose=False,
    )
    result = crew.kickoff()
except Exception as exc:  # noqa: BLE001 — 如实记录嵌入/存储失败
    # 其他 memory 运行时错误：降级无记忆重跑，保证案例仍可观察任务输出
    memory_enabled = False
    print("MEMORY_PARTIAL:", type(exc).__name__, exc)
    crew = Crew(
        agents=[note_taker],
        tasks=[task],
        memory=False,
        verbose=False,
    )
    result = crew.kickoff()

print("memory_enabled=", memory_enabled)
print(result.raw if hasattr(result, "raw") else result)
