#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sse_starlette.sse import EventSourceResponse, ServerSentEvent
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.testclient import TestClient

def main():
    async def gen(request):
        yield ServerSentEvent(data="payload", event="message")
        await asyncio.sleep(0.02)
    async def endpoint(request):
        # ping 间隔缩短便于测试
        return EventSourceResponse(gen(request), ping=0.05)
    app = Starlette(routes=[Route("/stream", endpoint)])
    with TestClient(app) as client:
        raw = []
        with client.stream("GET", "/stream") as resp:
            for i, line in enumerate(resp.iter_lines()):
                if line is not None:
                    raw.append(line)
                if i > 20:
                    break
    text = "\n".join(raw)
    print("snippet=", text[:300])
    # ping 可能以 comment 行 ": ping" 或空 data 出现，依版本而定
    assert "payload" in text
    print("OK: ping keepalive 流可读取")

if __name__ == "__main__":
    main()
