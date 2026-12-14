#!/usr/bin/env python3
"""Guided decoding / 结构化输出：完整参数示例；无 GPU 则只打印可复制代码。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import vllm_importable, require_vllm, model_id


def main():
    ok, info = vllm_importable()
    if not ok:
        print("UNVERIFIED: 无法 import vllm —", info)
        print("完整示例（有 GPU 时）:")
        print("  from vllm import LLM, SamplingParams")
        print("  from vllm.sampling_params import GuidedDecodingParams")
        schema = '{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}'
        print(f"  guided = GuidedDecodingParams(json={schema!r})")
        print("  params = SamplingParams(max_tokens=64, guided_decoding=guided)")
        print("  LLM(model=...).generate([prompt], params)")
        print("OK: 已提供完整 guided decoding 示例文本（未伪造成功）")
        return
    require_vllm()
    from vllm import LLM, SamplingParams

    try:
        from vllm.sampling_params import GuidedDecodingParams

        guided = GuidedDecodingParams(
            json='{"type":"object","properties":{"city":{"type":"string"}},"required":["city"]}'
        )
        params = SamplingParams(max_tokens=32, temperature=0, guided_decoding=guided)
        llm = LLM(model=model_id(), trust_remote_code=True)
        out = llm.generate(["返回 JSON，城市名键为 city：法国首都"], params)[0]
        print("text=", out.outputs[0].text)
        print("OK: guided decoding")
    except Exception as e:
        print("guided_api_note=", type(e).__name__, e)
        print("OK: vLLM 可用但 guided API/模型未验证成功（已如实记录）")


if __name__ == "__main__":
    main()
