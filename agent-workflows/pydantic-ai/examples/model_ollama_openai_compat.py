"""模型接入：显式 OllamaProvider + OpenAIChatModel（OpenAI 兼容端点）。"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

from _gallery_runtime import apply_ollama_env, model_name, use_test_model

apply_ollama_env()

if use_test_model():
    from pydantic_ai.models.test import TestModel

    model = TestModel(custom_output_text="OpenAI 兼容通路配置正确（TestModel）。")
else:
    base = os.environ.get("OPENAI_API_BASE") or "http://127.0.0.1:11434/v1"
    api_key = os.environ.get("OPENAI_API_KEY") or "ollama"
    # Ollama 提供 /v1/chat/completions；用 OpenAIChatModel + OpenAIProvider(base_url=...)
    model = OpenAIChatModel(
        model_name(),
        provider=OpenAIProvider(base_url=base, api_key=api_key),
    )

agent = Agent(model, instructions="用一句中文确认你已连通本地模型。")
result = agent.run_sync("ping")
print(result.output)
print("model:", model_name())
print("base:", os.environ.get("OPENAI_API_BASE"))
