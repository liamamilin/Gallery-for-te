"""stream-chat-tokens-gather: 流式打印 token，并汇总为完整文本。"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _gallery_runtime import apply_ollama_env

from langchain.chat_models import init_chat_model
from langchain_core.messages import AIMessageChunk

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

prompt = "用中文写一句关于可观测性的话，不超过 20 字。"
print(f"model={cfg['OPENAI_MODEL']} timeout={timeout_s}s think=False")
print("stream: ", end="", flush=True)

gathered: AIMessageChunk | None = None
empty_chunks = 0
content_chunks = 0
for chunk in model.stream(prompt):
    gathered = chunk if gathered is None else gathered + chunk
    piece = chunk.content if isinstance(chunk.content, str) else ""
    if piece:
        content_chunks += 1
        print(piece, end="", flush=True)
    else:
        empty_chunks += 1

print()
full_text = ""
if gathered is not None:
    full_text = gathered.text if hasattr(gathered, "text") else str(gathered.content or "")
print(f"content_chunks={content_chunks} empty_chunks={empty_chunks}")
print(f"gathered: {full_text}")
assert full_text.strip(), "expected non-empty gathered text"
assert content_chunks > 0, "expected at least one non-empty content chunk"
# Local thinking models may still emit empty heartbeat chunks; require meaningful stream.
ratio = content_chunks / max(content_chunks + empty_chunks, 1)
print(f"content_ratio={ratio:.3f}")
assert ratio >= 0.05 or content_chunks >= 3, (
    f"stream too noisy: content_chunks={content_chunks} empty_chunks={empty_chunks}"
)
