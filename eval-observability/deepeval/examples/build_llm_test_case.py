#!/usr/bin/env python3
from deepeval.test_case import LLMTestCase

def main():
    tc = LLMTestCase(
        input="法国首都是？",
        actual_output="巴黎",
        expected_output="巴黎",
        retrieval_context=["巴黎是法国首都"],
    )
    print("input=", tc.input)
    print("actual=", tc.actual_output)
    assert tc.expected_output == "巴黎"
    print("OK: LLMTestCase")

if __name__ == "__main__":
    main()
