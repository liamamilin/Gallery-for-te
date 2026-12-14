"""trim-then-ask: 超长历史 trim_messages 后再提问本地模型。"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _gallery_runtime import apply_ollama_env

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, trim_messages

cfg = apply_ollama_env()
timeout_s = float(os.environ.get("CHAT_TIMEOUT", "180"))
model = init_chat_model(
    cfg["OPENAI_MODEL"],
    model_provider="openai",
    base_url=cfg["OPENAI_API_BASE"],
    api_key=cfg["OPENAI_API_KEY"],
    timeout=timeout_s,
    max_retries=1,
    extra_body={"think": False},
)

# 构造偏长历史；token_counter=len 用「消息条数」近似预算
history = [
    SystemMessage("你是简洁的中文助手，回答不超过 30 字。"),
    HumanMessage("旧问：什么是 CPU？"),
    AIMessage("旧答：中央处理器，负责执行指令。"),
    HumanMessage("旧问：什么是内存？"),
    AIMessage("旧答：临时存放运行数据的存储。"),
    HumanMessage("旧问：什么是磁盘？"),
    AIMessage("旧答：持久化存储设备。"),
    HumanMessage("请只根据保留的上下文，用一句话回答：我们刚才最后在聊什么硬件？"),
]

# 预算 4 条消息：保留 system + 最近一轮完整对话 + 最新 human
trimmed = trim_messages(
    history,
    max_tokens=4,
    token_counter=len,
    strategy="last",
    start_on="human",
    include_system=True,
)

print(f"model={cfg['OPENAI_MODEL']} timeout={timeout_s}s")
print(f"before_count={len(history)} types={[m.type for m in history]}")
print(f"after_count={len(trimmed)} types={[m.type for m in trimmed]}")
assert len(trimmed) < len(history), "trim should drop older turns"
assert trimmed[0].type == "system", "system should be kept"

reply = model.invoke(trimmed)
text = reply.text if hasattr(reply, "text") else str(reply.content)
print(f"A: {text}")
assert text.strip(), "expected non-empty model reply after trim"
