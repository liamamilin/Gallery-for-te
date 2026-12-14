#!/usr/bin/env python3
"""完整离线 generate 示例：可 import 则跑；否则诚实退出 0 并打印要求。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_vllm, model_id

def main():
    require_vllm()
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_id(), trust_remote_code=True)
    params = SamplingParams(temperature=0.0, max_tokens=32)
    outs = llm.generate(["用一句话介绍 vLLM。"], params)
    text = outs[0].outputs[0].text
    print("text=", text)
    assert text.strip()
    print("OK: vLLM offline generate")

if __name__ == "__main__":
    main()
