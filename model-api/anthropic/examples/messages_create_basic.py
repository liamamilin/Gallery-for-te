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
        messages=[{"role": "user", "content": "用中文两个字回答：你好"}],
    )
    text = text_of(msg)
    print("mode=", mode)
    print("text=", text)
    assert text.strip()
    print("OK: messages.create")

if __name__ == "__main__":
    main()
