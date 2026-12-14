#!/usr/bin/env python3
import base64
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model, text_of

def main():
    # 1x1 PNG
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
    )
    b64 = base64.b64encode(png).decode()
    client, mode = make_client()
    msg = client.messages.create(
        model=model(),
        max_tokens=64,
        messages=[{
            "role": "user",
            "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}},
                {"type": "text", "text": "用一个词描述图片"},
            ],
        }],
    )
    print("mode=", mode)
    print("text=", text_of(msg))
    print("OK: vision local image")

if __name__ == "__main__":
    main()
