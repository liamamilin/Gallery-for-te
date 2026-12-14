#!/usr/bin/env python3
import base64
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
    )
    client, mode = make_client()
    if mode == "mock":
        resp = client.models.generate_content(model=model_name(), contents="describe image")
        print("text=", resp.text)
        print("OK: image describe (mock 文本路径)")
        return
    from google.genai import types
    parts = [
        types.Part.from_bytes(data=png, mime_type="image/png"),
        "用一个词描述图片",
    ]
    resp = client.models.generate_content(model=model_name(), contents=parts)
    print("text=", resp.text)
    print("OK: image bytes")

if __name__ == "__main__":
    main()
