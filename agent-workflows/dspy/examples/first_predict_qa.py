"""最小 Signature + Predict：短事实问答。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm()


class BasicQA(dspy.Signature):
    """用简短事实回答问题。"""

    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="一两句中文事实答案")


qa = dspy.Predict(BasicQA)
result = qa(question="巴黎是哪个国家的首都？")
print("question:", "巴黎是哪个国家的首都？")
print("answer:", result.answer)
