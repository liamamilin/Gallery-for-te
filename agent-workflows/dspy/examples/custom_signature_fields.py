"""多字段 Signature：从短文本抽出结构化字段。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy

from _gallery_runtime import configure_lm

configure_lm()


class TicketExtract(dspy.Signature):
    """从客服工单原文抽出结构化字段。"""

    text: str = dspy.InputField(desc="工单原文")
    category: str = dspy.OutputField(desc="类别：退款/物流/账号/其他")
    urgency: str = dspy.OutputField(desc="紧急度：低/中/高")
    summary: str = dspy.OutputField(desc="一句话中文摘要")


extract = dspy.Predict(TicketExtract)
text = "订单 #8821 已两周未发货，客户要求尽快退款，情绪激动。"
pred = extract(text=text)
print("text:", text)
print("category:", pred.category)
print("urgency:", pred.urgency)
print("summary:", pred.summary)
