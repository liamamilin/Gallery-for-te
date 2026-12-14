#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_backend, completion_kwargs
import litellm

def main():
    require_backend()
    kw = completion_kwargs()
    stream = litellm.completion(
        messages=[{"role": "user", "content": "用中文短句描述流式输出，不超过 20 字。"}],
        stream=True,
        **kw,
    )
    parts = []
    print("stream:", end=" ", flush=True)
    for chunk in stream:
        delta = chunk.choices[0].delta
        piece = delta.content or ""
        if piece:
            print(piece, end="", flush=True)
            parts.append(piece)
    print()
    gathered = "".join(parts).strip()
    print("gathered:", gathered)
    assert gathered
    print("OK: litellm 流式补全")

if __name__ == "__main__":
    main()
