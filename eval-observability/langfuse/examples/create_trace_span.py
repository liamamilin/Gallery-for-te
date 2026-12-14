#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock, MockLangfuse

def main():
    client, mode = make_client()
    if mode == "mock":
        tr = client.trace(name="rag-query")
        sp = tr.span(name="retrieve", input={"q": "巴黎"})
        sp.end(output={"docs": 2})
        client.flush()
        print(dump_mock(client))
        assert client.traces and client.traces[0].observations
    else:
        # SDK v2/v3 API 可能不同；用 start_as_current_span 或 trace 上下文
        try:
            from langfuse import observe
            @observe()
            def work():
                return "ok"
            print("result=", work())
            client.flush()
        except Exception:
            tr = client.trace(name="rag-query")
            print("trace=", getattr(tr, "id", tr))
            client.flush()
    print("OK: create trace/span mode=", mode)

if __name__ == "__main__":
    main()
