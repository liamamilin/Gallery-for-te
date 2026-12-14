"""Refine：用 reward_fn 约束答案必须是单个汉字国家名（替代已移除的 Assert）。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm(temperature=0.8, max_tokens=256)


class CapitalQA(dspy.Signature):
    """回答首都所属国家，答案尽量短。"""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="国家名，尽量短")


def short_country_reward(args, pred) -> float:
    text = str(pred.answer).strip().replace("。", "")
    # 奖励：不含空格、长度较短、看起来像国家名
    if " " in text or "\n" in text:
        return 0.0
    if 1 <= len(text) <= 6:
        return 1.0
    if len(text) <= 12:
        return 0.5
    return 0.0


base = dspy.Predict(CapitalQA)
refined = dspy.Refine(module=base, N=3, reward_fn=short_country_reward, threshold=1.0)
question = "东京是哪个国家的首都？"
pred = refined(question=question)
print("question:", question)
print("answer:", pred.answer)
print("reward:", short_country_reward({}, pred))
