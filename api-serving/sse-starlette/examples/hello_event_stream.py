#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import gen_hello, build_app
from starlette.testclient import TestClient

def main():
    async def handler(request):
        async for ev in gen_hello():
            yield ev
    app = build_app(handler)
    with TestClient(app) as client:
        lines = []
        with client.stream("GET", "/stream") as resp:
            assert resp.status_code == 200
            for line in resp.iter_lines():
                if line:
                    lines.append(line)
                    if len(lines) >= 6:
                        break
    print("lines=", lines[:6])
    assert any("你好" in x for x in lines)
    print("OK: EventSourceResponse hello 流")

if __name__ == "__main__":
    main()
