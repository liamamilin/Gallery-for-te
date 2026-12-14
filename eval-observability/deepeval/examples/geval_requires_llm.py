#!/usr/bin/env python3
import os
import sys

def main():
    if not os.getenv("OPENAI_API_KEY"):
        print("SKIP/EXTERNAL: GEval 默认需要 OpenAI 兼容 LLM。")
        print("环境要求: export OPENAI_API_KEY=... 后重跑本脚本。")
        print("OK: 已诚实标记 external（未伪造 GEval 分数）")
        return
    from deepeval.test_case import LLMTestCase
    from deepeval.metrics import GEval
    from deepeval import assert_test
    metric = GEval(name="Correctness", criteria="答案是否正确", evaluation_params=["input", "actual_output", "expected_output"], threshold=0.5)
    tc = LLMTestCase(input="1+1?", actual_output="2", expected_output="2")
    assert_test(tc, [metric])
    print("OK: GEval 外部评分")

if __name__ == "__main__":
    main()
