#!/usr/bin/env python3
"""展示自定义 metric 失败时 assert_test 抛错。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import KeywordOverlapMetric
from deepeval import assert_test
from deepeval.test_case import LLMTestCase

def main():
    tc = LLMTestCase(input="q", actual_output="zzz", expected_output="apple banana")
    metric = KeywordOverlapMetric(threshold=0.9)
    try:
        assert_test(tc, [metric])
        print("UNEXPECTED pass")
        raise SystemExit(1)
    except Exception as e:
        print("caught=", type(e).__name__)
        print("OK: 失败断言按预期抛错")

if __name__ == "__main__":
    main()
