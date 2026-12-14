#!/usr/bin/env python3
"""token_counter 与 completion_cost（本地 ollama 可能无价目 → 诚实处理）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_backend, completion_kwargs
import litellm

def main():
    model = require_backend()
    messages = [{"role": "user", "content": "hello litellm token helpers"}]
    n = litellm.token_counter(model=model, messages=messages)
    print("token_counter=", n)
    assert isinstance(n, int) and n > 0
    kw = completion_kwargs()
    r = litellm.completion(messages=[{"role": "user", "content": "只输出：1"}], **kw)
    try:
        cost = litellm.completion_cost(completion_response=r)
        print("completion_cost=", cost)
        print("OK: token_counter 与 completion_cost 均可用")
    except Exception as e:
        print(f"completion_cost unavailable for {model}: {type(e).__name__}: {e}")
        print("OK: token_counter 可用；completion_cost 对本地模型无价目时跳过（partial 诚实）")

if __name__ == "__main__":
    main()
