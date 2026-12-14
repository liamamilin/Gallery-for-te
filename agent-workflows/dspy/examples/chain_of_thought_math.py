"""ChainOfThought：逐步推理后再给数学答案。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm()


class MathQA(dspy.Signature):
    """解答小学算术题，答案只给最终数字。"""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="最终数字，不要单位外的长句")


solver = dspy.ChainOfThought(MathQA)
question = "商店原价 48 元，打八折后再减 5 元，应付多少元？"
pred = solver(question=question)
print("question:", question)
print("reasoning:", getattr(pred, "reasoning", ""))
print("answer:", pred.answer)
