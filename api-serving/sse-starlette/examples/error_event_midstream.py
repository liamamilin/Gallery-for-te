#!/usr/bin/env python3
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import build_app
from sse_starlette.sse import ServerSentEvent
from starlette.testclient import TestClient

def main():
    async def handler(request):
        yield ServerSentEvent(data="1", event="token")
        yield ServerSentEvent(data="boom", event="error")
        yield ServerSentEvent(data="2", event="token")
    app = build_app(handler)
    text = TestClient(app).get("/stream").text
    print(text)
    assert "event: error" in text
    print("OK: 中途 error 事件仍可推送")

if __name__ == "__main__":
    main()
