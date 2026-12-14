"""最小 Agent：无工具问候问答。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent

from _gallery_runtime import resolve_model

agent = Agent(
    resolve_model(test_text="你好！我是 PydanticAI 助手，可以帮你做问答与工具调用。"),
    instructions="你是友好的中文助手。用一两句完整中文打招呼，并简短介绍自己能帮忙什么。",
)

result = agent.run_sync("你好，请打个招呼。")
print(result.output)
