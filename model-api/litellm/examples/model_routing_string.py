#!/usr/bin/env python3
"""展示 provider/model 路由字符串如何决定后端。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import OLLAMA, CHAT, ollama_up, require_backend
import litellm

def main():
    require_backend()
    assert ollama_up()
    route = f"ollama/{CHAT}"
    print("routing_string=", route)
    print("api_base=", OLLAMA)
    r = litellm.completion(
        model=route,
        api_base=OLLAMA,
        messages=[{"role": "user", "content": "只输出数字 2"}],
        max_tokens=16,
        temperature=0,
        extra_body={"think": False},
    )
    print("reply:", r.choices[0].message.content)
    assert r.choices[0].message.content
    print("OK: ollama/<model> 路由串生效")

if __name__ == "__main__":
    main()
