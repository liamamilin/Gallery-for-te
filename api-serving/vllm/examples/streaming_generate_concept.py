#!/usr/bin/env python3
"""流式：优先尝试引擎流式 API；不可用则说明用 OpenAI 兼容流式客户端。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_vllm, model_id

def main():
    require_vllm()
    # 离线 LLM 对象通常非 token 流；服务端 stream=True 更常见
    print("NOTE: 离线 LLM.generate 一般返回完整序列；流式请用 OpenAI 兼容 server：")
    print("  client.chat.completions.create(..., stream=True)")
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_id(), trust_remote_code=True)
    out = llm.generate(["stream demo"], SamplingParams(max_tokens=8, temperature=0))[0]
    print("offline_text=", out.outputs[0].text)
    print("OK: 离线完成 + 流式路径说明")

if __name__ == "__main__":
    main()
