#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    client, mode = make_client()
    chunks = []
    for ev in client.models.generate_content_stream(model=model_name(), contents="说嗨"):
        t = getattr(ev, "text", None) or ""
        if t:
            chunks.append(t)
    joined = "".join(chunks)
    print("mode=", mode)
    print("stream=", joined)
    assert joined.strip()
    print("OK: generate_content_stream")

if __name__ == "__main__":
    main()
