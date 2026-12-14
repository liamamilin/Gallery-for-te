#!/usr/bin/env python3
"""DeepEval Gallery：无云端 Key 时用自定义 metric / 本地启发式。"""
from __future__ import annotations
import os
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase


class KeywordOverlapMetric(BaseMetric):
    """不调用 LLM：用词重叠率当分数。"""
    def __init__(self, threshold: float = 0.3):
        self.threshold = threshold
        self.score = 0.0
        self.success = False
        self.reason = ""
        self.strict_mode = False
        self.async_mode = False

    def measure(self, test_case: LLMTestCase):
        ref = set((test_case.expected_output or "").lower().split())
        act = set((test_case.actual_output or "").lower().split())
        if not ref:
            self.score = 0.0
        else:
            self.score = len(ref & act) / len(ref)
        self.success = self.score >= self.threshold
        self.reason = f"overlap={self.score:.2f}"
        return self.score

    async def a_measure(self, test_case: LLMTestCase):
        return self.measure(test_case)

    def is_successful(self):
        return self.success

    @property
    def __name__(self):
        return "KeywordOverlapMetric"


def has_openai() -> bool:
    return bool(os.getenv("OPENAI_API_KEY") or os.getenv("DEEPEVAL_API_KEY"))
