"""最小 CodeAgent：用代码动作完成算术任务。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent

from _gallery_runtime import make_openai_model


def main() -> None:
    model = make_openai_model()
    agent = CodeAgent(
        tools=[],
        model=model,
        max_steps=6,
        verbosity_level=1,
    )
    task = (
        "只用 Python 算术计算：从 1 加到 20 的和是多少？"
        "把最终数字作为 final_answer。"
    )
    result = agent.run(task)
    print("=== RESULT ===")
    print(result)


if __name__ == "__main__":
    main()
