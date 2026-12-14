#!/usr/bin/env python3
"""num_retries：对瞬时失败重试（用 Router 配置）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import OLLAMA, CHAT, require_backend
import litellm
from litellm import Router

def main():
    require_backend()
    model = f"ollama/{CHAT}"
    router = Router(
        model_list=[{
            "model_name": "local-chat",
            "litellm_params": {
                "model": model,
                "api_base": OLLAMA,
                "extra_body": {"think": False},
            },
        }],
        num_retries=2,
        timeout=120,
    )
    r = router.completion(
        model="local-chat",
        messages=[{"role": "user", "content": "只输出：retry-ok"}],
        max_tokens=32,
        temperature=0,
    )
    text = r.choices[0].message.content or ""
    print("reply:", text)
    assert text.strip()
    print("OK: Router(num_retries=2) 完成补全")

if __name__ == "__main__":
    main()
