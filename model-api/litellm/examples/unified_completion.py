#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_backend, completion_kwargs
import litellm

def main():
    model = require_backend()
    kw = completion_kwargs()
    print("model=", model)
    r = litellm.completion(
        messages=[{"role": "user", "content": "用中文五个字以内回答：1+1=?"}],
        **kw,
    )
    text = r.choices[0].message.content or ""
    print("reply:", text)
    assert text.strip()
    print("OK: litellm.completion 统一补全成功")

if __name__ == "__main__":
    main()
