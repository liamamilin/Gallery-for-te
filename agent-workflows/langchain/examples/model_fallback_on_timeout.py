"""model-fallback-on-timeout: 主链故意超时失败，with_fallbacks 回退到本地模型。"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _gallery_runtime import apply_ollama_env

from langchain.chat_models import init_chat_model
from langchain_core.runnables import RunnableLambda

cfg = apply_ollama_env()
timeout_s = float(os.environ.get("CHAT_TIMEOUT", "180"))
backup_model = init_chat_model(
    cfg["OPENAI_MODEL"],
    model_provider="openai",
    base_url=cfg["OPENAI_API_BASE"],
    api_key=cfg["OPENAI_API_KEY"],
    timeout=timeout_s,
    max_retries=1,
    extra_body={"think": False},
)


def primary_timeout(_: str) -> str:
    # 故意失败：生产里可能是主云模型超时 / 5xx
    raise TimeoutError("primary model timed out")


def backup_local(text: str) -> str:
    msg = backup_model.invoke(f"用中文极简回答（不超过 20 字）：{text}")
    body = msg.text if hasattr(msg, "text") else str(msg.content)
    return f"[fallback] {body}"


chain = RunnableLambda(primary_timeout).with_fallbacks(
    [RunnableLambda(backup_local)],
    exceptions_to_handle=(TimeoutError,),
)

question = "什么是超时回退？"
print(f"model_backup={cfg['OPENAI_MODEL']} timeout={timeout_s}s")
print(f"Q: {question}")
result = chain.invoke(question)
print(f"A: {result}")
assert str(result).startswith("[fallback]"), "expected fallback path"
assert len(str(result)) > len("[fallback] "), "expected model text after fallback tag"
