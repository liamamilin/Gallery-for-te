"""用 run(stream=True) 与 memory 观察中间步骤。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent, tool

from _gallery_runtime import make_openai_model


@tool
def double(n: int) -> int:
    """把整数翻倍。

    Args:
        n: 要翻倍的整数。
    """
    return n * 2


def main() -> None:
    model = make_openai_model()
    agent = CodeAgent(
        tools=[double],
        model=model,
        max_steps=6,
        verbosity_level=0,
    )
    task = "调用 double 把 21 翻倍，再把结果作为 final_answer。"

    print("=== STREAMING STEPS ===")
    final = None
    for event in agent.run(task, stream=True):
        # stream 模式下逐步 yield MemoryStep / 中间对象
        name = type(event).__name__
        print(f"- yielded: {name}")
        final = event

    print("=== LAST YIELD ===")
    print(final)
    print("=== REPLAY ===")
    agent.replay(detailed=False)
    print("=== MESSAGE VIEW (truncated) ===")
    msgs = agent.write_memory_to_messages()
    for m in msgs[:8]:
        role = getattr(m, "role", None) or (m.get("role") if isinstance(m, dict) else "?")
        content = getattr(m, "content", None) or (m.get("content") if isinstance(m, dict) else m)
        text = str(content)
        if len(text) > 160:
            text = text[:160] + "…"
        print(f"[{role}] {text}")


if __name__ == "__main__":
    main()
