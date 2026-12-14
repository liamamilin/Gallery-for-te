#!/usr/bin/env python3
import deepeval
from deepeval.test_case import LLMTestCase
print("deepeval=", getattr(deepeval, "__version__", "?"))
print("LLMTestCase=", LLMTestCase)
print("OK: deepeval 导入")
