#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import has_keys, make_client

def main():
    mode_hint = "external" if has_keys() else "mock"
    client, mode = make_client()
    print("keys_present=", has_keys())
    print("mode=", mode)
    assert mode == mode_hint or mode in ("mock", "external")
    print("OK: Langfuse 模式解析", type(client).__name__)

if __name__ == "__main__":
    main()
