"""配置 Ollama OpenAI 兼容端点上的 dspy.LM 并做一次冒烟调用。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import DEFAULT_BASE, DEFAULT_MODEL, FALLBACK_MODEL, configure_lm

model = os.environ.get("DSPY_MODEL") or DEFAULT_MODEL
print("api_base:", os.environ.get("OPENAI_API_BASE", DEFAULT_BASE))
print("model:", model)
print("fallback_hint:", FALLBACK_MODEL)

lm = configure_lm(model=model, temperature=0.0, max_tokens=64)
print("lm_model:", lm.model)

smoke = dspy.Predict("prompt -> reply")
out = smoke(prompt="只回复两个字：就绪")
print("reply:", out.reply)
