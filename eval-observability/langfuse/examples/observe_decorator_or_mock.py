#!/usr/bin/env python3
"""有密钥尝试 @observe；否则用 mock 包装函数。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import has_keys, make_client, dump_mock, MockLangfuse

def main():
    if has_keys() and not __import__("os").getenv("LANGFUSE_FORCE_MOCK"):
        try:
            from langfuse import observe
            @observe(name="add")
            def add(a, b):
                return a + b
            print("sum=", add(2, 3))
            make_client()[0].flush()
            print("OK: @observe decorator (external)")
            return
        except Exception as e:
            print("observe_fallback=", type(e).__name__, e)
    client = MockLangfuse()
    tr = client.trace(name="add")
    sp = tr.span(name="add", input={"a": 2, "b": 3})
    sp.end(output=5)
    client.flush()
    print(dump_mock(client))
    print("OK: mock observe 等价记录")

if __name__ == "__main__":
    main()
