#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model

def main():
    client, mode = make_client()
    chunks = []
    with client.messages.stream(
        model=model(),
        max_tokens=64,
        messages=[{"role": "user", "content": "说嗨"}],
    ) as stream:
        for text in stream.text_stream:
            chunks.append(text)
    joined = "".join(chunks)
    print("mode=", mode)
    print("stream=", joined)
    assert joined.strip()
    print("OK: messages.stream")

if __name__ == "__main__":
    main()
