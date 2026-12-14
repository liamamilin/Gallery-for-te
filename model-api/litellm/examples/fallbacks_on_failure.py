#!/usr/bin/env python3
"""主模型名故意无效，fallback 到本机 ollama 模型。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import OLLAMA, CHAT, require_backend
import litellm

def main():
    require_backend()
    bad = "ollama/this-model-does-not-exist-xyz"
    good = f"ollama/{CHAT}"
    print("primary=", bad, "fallback=", good)
    r = litellm.completion(
        model=bad,
        api_base=OLLAMA,
        messages=[{"role": "user", "content": "只输出：fallback-ok"}],
        max_tokens=32,
        temperature=0,
        fallbacks=[good],
        extra_body={"think": False},
    )
    text = r.choices[0].message.content or ""
    print("reply:", text)
    # 某些版本 fallback 需要 Router；若直接失败则用 Router 再试
    if not text.strip():
        raise SystemExit("empty")
    print("OK: fallbacks 在主模型失败后切到可用模型")

if __name__ == "__main__":
    main()
