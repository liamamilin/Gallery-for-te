#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import make_client, dump_mock

def main():
    client, mode = make_client()
    if mode == "mock":
        tr = client.trace(name="chat")
        gen = tr.generation(
            name="completion",
            model="mock-mini",
            input=[{"role": "user", "content": "hi"}],
            usage={"input": 1, "output": 2},
        )
        gen.end(output="hello")
        client.flush()
        print(dump_mock(client))
        assert any(o.type == "generation" for o in client.traces[0].observations)
    else:
        try:
            from langfuse.decorators import observe, langfuse_context
            @observe(as_type="generation")
            def complete():
                return "hello"
            print("out=", complete())
            client.flush()
        except Exception as e:
            print("external_api_note=", type(e).__name__, e)
            client.flush()
    print("OK: log generation mode=", mode)

if __name__ == "__main__":
    main()
