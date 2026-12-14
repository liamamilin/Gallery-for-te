#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name, resolve_mode

def main():
    client, mode = make_client()
    if mode == "mock":
        resp = client.models.generate_content(model=model_name(), contents="你好")
        print("text=", resp.text)
        print("OK: system_instruction (mock 无真实遵从校验)")
        return
    from google.genai import types
    cfg = types.GenerateContentConfig(system_instruction="只回答一个汉字。")
    resp = client.models.generate_content(model=model_name(), contents="你好吗", config=cfg)
    print("text=", resp.text)
    print("OK: system_instruction")

if __name__ == "__main__":
    main()
