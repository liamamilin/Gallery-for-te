#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model

def main():
    client, mode = make_client()
    msg = client.messages.create(
        model=model(),
        max_tokens=32,
        messages=[{"role": "user", "content": "ping"}],
    )
    print("mode=", mode)
    print("input_tokens=", msg.usage.input_tokens)
    print("output_tokens=", msg.usage.output_tokens)
    assert msg.usage.input_tokens >= 0
    print("OK: usage tokens")

if __name__ == "__main__":
    main()
