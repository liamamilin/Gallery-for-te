"""用 OpenAIModel（OpenAIServerModel 别名）与 LiteLLMModel 接入本机 Ollama。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent, OpenAIModel, OpenAIServerModel

from _gallery_runtime import apply_ollama_env, make_litellm_model, make_openai_model


def main() -> None:
    env = apply_ollama_env()
    print("env:", env)
    print("OpenAIServerModel is OpenAIModel:", OpenAIServerModel is OpenAIModel)

    # 路径 A：OpenAI 兼容客户端直连 Ollama
    model_a = make_openai_model()
    agent_a = CodeAgent(tools=[], model=model_a, max_steps=4, verbosity_level=0)
    out_a = agent_a.run("计算 17*19，只返回最终数字。")
    print("=== OpenAIModel RESULT ===")
    print(out_a)

    # 路径 B：LiteLLM 路由 openai/<model>
    model_b = make_litellm_model()
    agent_b = CodeAgent(tools=[], model=model_b, max_steps=4, verbosity_level=0)
    out_b = agent_b.run("计算 21+34，只返回最终数字。")
    print("=== LiteLLMModel RESULT ===")
    print(out_b)


if __name__ == "__main__":
    main()
