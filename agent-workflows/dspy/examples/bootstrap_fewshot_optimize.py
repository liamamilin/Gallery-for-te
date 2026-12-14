"""BootstrapFewShot：小样本编译 demos 提升情感分类。"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dspy
from dspy.teleprompt import BootstrapFewShot

from _gallery_runtime import configure_lm

configure_lm(temperature=0.7, max_tokens=512)


class Sentiment(dspy.Signature):
    """判断中文短评情感。"""

    review: str = dspy.InputField()
    sentiment: str = dspy.OutputField(desc="只能是 正面 或 负面")


def metric(example, pred, trace=None) -> bool:
    gold = str(example.sentiment).strip()
    got = str(pred.sentiment).strip()
    return gold in got or got in gold


trainset = [
    dspy.Example(review="物流很快，包装完好，非常满意。", sentiment="正面").with_inputs("review"),
    dspy.Example(review="质量太差，用一天就坏了。", sentiment="负面").with_inputs("review"),
    dspy.Example(review="客服态度很好，问题解决迅速。", sentiment="正面").with_inputs("review"),
    dspy.Example(review="发错颜色，退换很麻烦。", sentiment="负面").with_inputs("review"),
]

program = dspy.Predict(Sentiment)
teleprompter = BootstrapFewShot(
    metric=metric,
    max_bootstrapped_demos=2,
    max_labeled_demos=4,
    max_rounds=1,
    max_errors=10,
)
compiled = teleprompter.compile(student=program, trainset=trainset)

test_review = "屏幕清晰，续航也不错，推荐购买。"
pred = compiled(review=test_review)
print("train_size:", len(trainset))
print("review:", test_review)
print("sentiment:", pred.sentiment)
demos = getattr(compiled, "demos", None)
if demos is not None:
    print("demos:", len(demos))
else:
    # demos 挂在内部 Predict 上
    for name, pred_mod in compiled.named_predictors():
        print(f"predictor={name} demos={len(getattr(pred_mod, 'demos', []) or [])}")
