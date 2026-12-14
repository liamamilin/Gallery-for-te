#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock

def main():
    client, mode = make_client()
    # 嵌套结构在 mock 中用 children 列表表达；真实 SDK 用上下文
    if mode != "mock":
        print("NOTE: 有密钥时仍演示 mock 结构一致性；强制 mock 嵌套")
        from _gallery_runtime import MockLangfuse
        client = MockLangfuse()
        mode = "mock"
    tr = client.trace(name="pipeline")
    retrieve = tr.span(name="retrieve", input={"q": "x"})
    retrieve.end(output={"k": 3})
    gen = tr.generation(name="answer", model="mock", input="x")
    gen.end(output="y")
    client.flush()
    print(dump_mock(client))
    names = [o.name for o in client.traces[0].observations]
    assert names == ["retrieve", "answer"]
    print("OK: nested spans (mock 结构)")

if __name__ == "__main__":
    main()
