"""init-chat-model-timeout: 用 init_chat_model 连本地 Ollama，带 timeout 完成一次问答。"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _gallery_runtime import apply_ollama_env

from langchain.chat_models import init_chat_model

cfg = apply_ollama_env()
model_name = cfg["OPENAI_MODEL"]
timeout_s = float(os.environ.get("CHAT_TIMEOUT", "180"))

model = init_chat_model(
    model_name,
    model_provider="openai",
    base_url=cfg["OPENAI_API_BASE"],
    api_key=cfg["OPENAI_API_KEY"],
    timeout=timeout_s,
    max_retries=1,
    # 本地思考模型默认会很长；Gallery 冒烟关闭 think，专注演示 timeout 配置
    extra_body={"think": False},
)

question = "用中文一句话说明什么是 SQLite。"
print(f"model={model_name} timeout={timeout_s}s")
print(f"Q: {question}")
reply = model.invoke(question)
text = reply.text if hasattr(reply, "text") else str(reply.content)
print(f"A: {text}")
assert text.strip(), "expected non-empty reply"
