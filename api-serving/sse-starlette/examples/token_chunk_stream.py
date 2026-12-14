#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import build_app
from sse_starlette.sse import ServerSentEvent
from starlette.testclient import TestClient

TOKENS = ["流", "式", "输", "出"]

def main():
    async def handler(request):
        for t in TOKENS:
            yield ServerSentEvent(data=t, event="token")
            await asyncio.sleep(0.005)
        yield ServerSentEvent(data="[DONE]", event="done")
    app = build_app(handler)
    body = []
    with TestClient(app) as client:
        with client.stream("GET", "/stream") as resp:
            for line in resp.iter_lines():
                if line:
                    body.append(line)
    joined = "\n".join(body)
    print(joined[:200])
    assert "event: token" in joined
    assert "event: done" in joined
    print("OK: token chunk stream")

if __name__ == "__main__":
    main()
