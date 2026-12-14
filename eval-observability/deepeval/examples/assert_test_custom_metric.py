#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import KeywordOverlapMetric
from deepeval import assert_test
from deepeval.test_case import LLMTestCase

def main():
    tc = LLMTestCase(input="q", actual_output="hello world", expected_output="hello")
    metric = KeywordOverlapMetric(threshold=0.5)
    assert_test(tc, [metric])
    print("OK: assert_test 通过自定义 metric")

if __name__ == "__main__":
    main()
