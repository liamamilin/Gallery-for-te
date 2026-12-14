#!/usr/bin/env python3
"""用 span 描述一次「类 LLM 补全」：模型名、token、耗时属性。"""
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer

def fake_complete(prompt: str) -> str:
    time.sleep(0.05)
    return f"echo:{prompt[:20]}"

def main():
    tracer, provider = setup_tracer()
    prompt = "用一句话介绍可观测性"
    with tracer.start_as_current_span("llm.completion") as span:
        span.set_attribute("gen_ai.system", "gallery-mock")
        span.set_attribute("gen_ai.request.model", "mock-mini")
        span.set_attribute("gen_ai.prompt", prompt)
        out = fake_complete(prompt)
        span.set_attribute("gen_ai.completion", out)
        span.set_attribute("gen_ai.usage.input_tokens", len(prompt))
        span.set_attribute("gen_ai.usage.output_tokens", len(out))
        print("completion=", out)
    provider.force_flush()
    print("OK: LLM-ish completion span")

if __name__ == "__main__":
    main()
