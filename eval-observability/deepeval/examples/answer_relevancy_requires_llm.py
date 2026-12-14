#!/usr/bin/env python3
import os

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("SKIP/EXTERNAL: AnswerRelevancyMetric 需要 LLM/Embedding。")
        print("环境要求: OPENAI_API_KEY + 网络访问。")
        print("OK: 已诚实标记 external")
        return
    from deepeval.test_case import LLMTestCase
    from deepeval.metrics import AnswerRelevancyMetric
    from deepeval import assert_test
    m = AnswerRelevancyMetric(threshold=0.5)
    tc = LLMTestCase(input="法国首都?", actual_output="巴黎是法国首都。")
    assert_test(tc, [m])
    print("OK: AnswerRelevancy 外部评分")

if __name__ == "__main__":
    main()
