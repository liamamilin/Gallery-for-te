"""自定义 dspy.Module：先分类再生成回复的两段管道。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm()


class ClassifyIntent(dspy.Signature):
    """判断用户意图类别。"""

    message: str = dspy.InputField()
    intent: str = dspy.OutputField(desc="greeting / refund / shipping / other")


class DraftReply(dspy.Signature):
    """按意图草拟客服回复。"""

    message: str = dspy.InputField()
    intent: str = dspy.InputField()
    reply: str = dspy.OutputField(desc="两三句中文客服回复")


class SupportPipeline(dspy.Module):
    def __init__(self):
        super().__init__()
        self.classify = dspy.Predict(ClassifyIntent)
        self.draft = dspy.Predict(DraftReply)

    def forward(self, message: str):
        intent_pred = self.classify(message=message)
        reply_pred = self.draft(message=message, intent=intent_pred.intent)
        return dspy.Prediction(intent=intent_pred.intent, reply=reply_pred.reply)


pipeline = SupportPipeline()
message = "你好，我上周买的耳机还没发货，能帮我查一下物流吗？"
out = pipeline(message=message)
print("message:", message)
print("intent:", out.intent)
print("reply:", out.reply)
