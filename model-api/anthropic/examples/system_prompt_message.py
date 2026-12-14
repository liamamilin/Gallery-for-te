#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model, text_of

def main():
    client, mode = make_client()
    msg = client.messages.create(
        model=model(),
        max_tokens=64,
        system="你是只回答一个汉字的助手。",
        messages=[{"role": "user", "content": "你好"}],
    )
    print("mode=", mode)
    print("text=", text_of(msg))
    print("OK: system prompt")

if __name__ == "__main__":
    main()
