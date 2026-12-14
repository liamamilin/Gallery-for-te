#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, model_name

def main():
    client, mode = make_client()
    resp = client.models.generate_content(model=model_name(), contents="用中文两个字打招呼")
    text = getattr(resp, "text", None) or ""
    print("mode=", mode)
    print("text=", text)
    assert str(text).strip()
    print("OK: generate_content")

if __name__ == "__main__":
    main()
