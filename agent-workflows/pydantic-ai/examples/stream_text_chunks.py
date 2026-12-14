"""流式输出：run_stream_sync + stream_text 收集文本块。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent

from _gallery_runtime import resolve_model

agent = Agent(
    resolve_model(test_text="Python 适合做 AI 编排，因为生态成熟、类型提示友好。"),
    instructions="用两三句中文简短回答，不要列清单。",
)

chunks: list[str] = []
with agent.run_stream_sync("用一句话说明 Python 为什么适合做 AI 编排？") as response:
    for text in response.stream_text(delta=True):
        chunks.append(text)
        print(text, end="", flush=True)
print()
print("---")
print(f"chunks={len(chunks)} total_chars={sum(len(c) for c in chunks)}")
print("joined:", "".join(chunks))
