#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    client, mode = make_client()
    if mode == "mock":
        class C:
            temperature = 0.2
            max_output_tokens = 32
        resp = client.models.generate_content(model=model_name(), contents="hi", config=C())
        print("text=", resp.text)
        print("OK: temperature config (mock)")
        return
    from google.genai import types
    cfg = types.GenerateContentConfig(temperature=0.2, max_output_tokens=32)
    resp = client.models.generate_content(model=model_name(), contents="用一个词说你好", config=cfg)
    print("text=", resp.text)
    print("OK: temperature config")

if __name__ == "__main__":
    main()
