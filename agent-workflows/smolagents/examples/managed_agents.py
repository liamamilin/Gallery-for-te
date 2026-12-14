"""主从 Agent：经理委派给带本地查询工具的子 Agent。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from smolagents import CodeAgent, tool

from _gallery_runtime import make_openai_model

FAQ = {
    "refund": "退款需在签收后 7 天内申请，原路退回，3–5 个工作日到账。",
    "shipping": "江浙沪次日达，其他地区 2–4 天；满 99 包邮。",
    "hours": "客服工作时间 09:00–21:00（北京时间）。",
}


@tool
def faq_lookup(topic: str) -> str:
    """按主题查询本地 FAQ。

    Args:
        topic: 主题关键词，如 refund / shipping / hours。
    """
    key = topic.strip().lower()
    for k, v in FAQ.items():
        if k in key or key in k:
            return v
    return "未找到相关 FAQ。可用主题: refund, shipping, hours"


def main() -> None:
    model = make_openai_model()

    specialist = CodeAgent(
        tools=[faq_lookup],
        model=model,
        name="faq_specialist",
        description=(
            "专门查询退款/物流/客服时间等 FAQ。"
            "输入应是简短主题词，例如 refund 或 shipping。"
        ),
        max_steps=4,
        verbosity_level=1,
    )

    manager = CodeAgent(
        tools=[],
        model=model,
        managed_agents=[specialist],
        max_steps=8,
        verbosity_level=1,
    )

    task = (
        "用户问：退款规则是什么？请委派给 faq_specialist，"
        "再把答案整理成一句中文回复。"
    )
    result = manager.run(task)
    print("=== RESULT ===")
    print(result)


if __name__ == "__main__":
    main()
