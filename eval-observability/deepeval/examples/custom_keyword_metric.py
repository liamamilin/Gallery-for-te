#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import KeywordOverlapMetric
from deepeval.test_case import LLMTestCase

def main():
    m = KeywordOverlapMetric(threshold=0.5)
    tc = LLMTestCase(input="q", actual_output="paris is capital", expected_output="paris capital")
    score = m.measure(tc)
    print("score=", score, "success=", m.is_successful(), "reason=", m.reason)
    assert m.is_successful()
    print("OK: 自定义非 LLM metric")

if __name__ == "__main__":
    main()
