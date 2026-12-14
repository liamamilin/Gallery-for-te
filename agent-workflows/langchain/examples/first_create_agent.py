"""从零创建一个无工具问候 Agent（LangChain 1.x create_agent）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent

from _gallery_runtime import apply_ollama_env, chat_model_string

apply_ollama_env()

agent = create_agent(
    model=chat_model_string(),
    tools=[],
    system_prompt="你是友好的中文助手。用一两句完整中文打招呼，并简短介绍自己能帮忙什么。",
)

result = agent.invoke(
    {"messages": [{"role": "user", "content": "你好，请打个招呼。"}]}
)
print(result["messages"][-1].content)
