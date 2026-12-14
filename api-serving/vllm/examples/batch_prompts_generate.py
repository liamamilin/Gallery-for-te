#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_vllm, model_id

def main():
    require_vllm()
    from vllm import LLM, SamplingParams
    llm = LLM(model=model_id(), trust_remote_code=True)
    prompts = ["1+1=", "2+2=", "3+3="]
    outs = llm.generate(prompts, SamplingParams(max_tokens=8, temperature=0))
    texts = [o.outputs[0].text for o in outs]
    print("texts=", texts)
    assert len(texts) == 3
    print("OK: batch prompts")

if __name__ == "__main__":
    main()
