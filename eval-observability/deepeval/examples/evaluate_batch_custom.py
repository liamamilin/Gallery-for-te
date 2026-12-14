#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import KeywordOverlapMetric
from deepeval import evaluate
from deepeval.test_case import LLMTestCase

def main():
    cases = [
        LLMTestCase(input="1", actual_output="red apple", expected_output="apple"),
        LLMTestCase(input="2", actual_output="blue sky", expected_output="sky"),
    ]
    metrics = [KeywordOverlapMetric(threshold=0.4)]
    result = evaluate(test_cases=cases, metrics=metrics)
    print("result_type=", type(result).__name__)
    print("OK: evaluate 批跑自定义 metric")

if __name__ == "__main__":
    main()
