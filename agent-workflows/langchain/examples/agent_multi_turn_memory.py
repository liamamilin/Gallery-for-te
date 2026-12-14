"""用 create_agent + InMemorySaver 在同一 thread 记住用户名字。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

from _gallery_runtime import apply_ollama_env, chat_model_string

apply_ollama_env()

checkpointer = InMemorySaver()
agent = create_agent(
    model=chat_model_string(),
    tools=[],
    system_prompt=(
        "你是友好的中文助手。"
        "若用户自我介绍名字，记住它；"
        "之后被问到「我是谁」或「你记得我的名字吗」时，必须用该名字回答。"
    ),
    checkpointer=checkpointer,
)

cfg = {"configurable": {"thread_id": "demo-memory-thread"}}

# 第一轮：登记名字
agent.invoke(
    {"messages": [{"role": "user", "content": "你好，我叫林沫。"}]},
    cfg,
)

# 第二轮：同一 thread 应叫出名字
second = agent.invoke(
    {"messages": [{"role": "user", "content": "请问我是谁？请直接说出我的名字。"}]},
    cfg,
)
print("=== same thread ===")
print(second["messages"][-1].content)

# 对照：错误 thread_id 不应记得林沫
other = agent.invoke(
    {"messages": [{"role": "user", "content": "请问我是谁？请直接说出我的名字。"}]},
    {"configurable": {"thread_id": "other-thread"}},
)
print("=== other thread ===")
print(other["messages"][-1].content)
