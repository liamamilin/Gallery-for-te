"""假文档检索 + 生成：不依赖外部向量库。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm()

DOCS = [
    "DSPy 用 Signature 声明输入输出字段，再用 Module 组合预测逻辑。",
    "BootstrapFewShot 会根据 metric 筛出成功轨迹，写入 predictor.demos。",
    "本机可用 dspy.LM('openai/<model>', api_base='http://127.0.0.1:11434/v1', api_key='ollama') 接 Ollama。",
    "ReAct 模块在循环中选择工具，直到产出 Signature 规定的答案字段。",
]


def fake_retrieve(query: str, k: int = 2) -> list[str]:
    """按关键词重叠做极简检索，演示用。"""
    q = set(query.lower())
    scored = []
    for doc in DOCS:
        overlap = len(q & set(doc.lower()))
        scored.append((overlap, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for _, d in scored[:k]]


class AnswerFromContext(dspy.Signature):
    """只根据给定上下文回答；上下文没有的信息要明确说不知道。"""

    context: str = dspy.InputField()
    question: str = dspy.InputField()
    answer: str = dspy.OutputField(desc="中文答案")


class FakeRAG(dspy.Module):
    def __init__(self, k: int = 2):
        super().__init__()
        self.k = k
        self.generate = dspy.ChainOfThought(AnswerFromContext)

    def forward(self, question: str):
        passages = fake_retrieve(question, k=self.k)
        context = "\n".join(f"- {p}" for p in passages)
        pred = self.generate(context=context, question=question)
        return dspy.Prediction(context=context, answer=pred.answer, passages=passages)


rag = FakeRAG(k=2)
question = "怎样用 DSPy 接本地 Ollama？"
out = rag(question=question)
print("question:", question)
print("passages:")
for i, p in enumerate(out.passages, 1):
    print(f"  {i}. {p}")
print("answer:", out.answer)
