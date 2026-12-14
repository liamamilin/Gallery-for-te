#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_vllm, model_id

def main():
    require_vllm()
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_id(), trust_remote_code=True)
    params = SamplingParams(temperature=0.8, top_p=0.9, max_tokens=16, presence_penalty=0.0)
    print("params=", params)
    outs = llm.generate(["Say hi in Chinese:"], params)
    print("text=", outs[0].outputs[0].text)
    print("OK: SamplingParams")

if __name__ == "__main__":
    main()
