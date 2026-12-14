#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, resolve_mode, model_name

def main():
    client, mode = make_client()
    print("mode=", mode)
    print("model=", model_name())
    print("client=", type(client).__name__)
    assert mode == resolve_mode()
    print("OK: google-genai 客户端模式")

if __name__ == "__main__":
    main()
