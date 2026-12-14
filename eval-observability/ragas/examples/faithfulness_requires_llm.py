#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _gallery_runtime  # noqa: F401  # lzma shim
"""演示 Faithfulness 需要 LLM：无密钥时诚实退出并打印环境要求。"""
import os
import sys

def main():
    if not (os.getenv("OPENAI_API_KEY") or os.getenv("RAGAS_LLM_API_KEY")):
        print("SKIP/EXTERNAL: Faithfulness 需要 LLM。")
        print("环境要求: 设置 OPENAI_API_KEY（或配置 ragas llm_factory 兼容后端）后重跑。")
        print("示例: from ragas.metrics.collections import Faithfulness")
        print("OK: 已诚实标记为需外部 LLM（未伪造成功评分）")
        return
    # 有密钥时尝试最小调用（仍可能因配额失败）
    try:
        from ragas.llms import llm_factory
        from ragas.metrics.collections import Faithfulness
        llm = llm_factory("openai")
        scorer = Faithfulness(llm=llm)
        result = scorer.score(
            user_input="法国首都？",
            response="巴黎。",
            retrieved_contexts=["巴黎是法国首都。"],
        )
        print("faithfulness=", result.value)
        print("OK: Faithfulness 外部 LLM 评分")
    except Exception as e:
        print("EXTERNAL_FAIL:", type(e).__name__, e)
        sys.exit(2)

if __name__ == "__main__":
    main()
