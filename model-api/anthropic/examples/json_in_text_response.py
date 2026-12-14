#!/usr/bin/env python3
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model, text_of

def main():
    client, mode = make_client()
    msg = client.messages.create(
        model=model(),
        max_tokens=128,
        messages=[{"role": "user", "content": "只输出 JSON：{\"city\": string, \"temp\": number}，城市杭州。"}],
    )
    text = text_of(msg)
    print("mode=", mode)
    print("text=", text)
    # mock 保证可解析；external 尽力
    start = text.find("{")
    end = text.rfind("}")
    if start >= 0 and end > start:
        obj = json.loads(text[start : end + 1])
        print("parsed=", obj)
    print("OK: JSON text response")

if __name__ == "__main__":
    main()
