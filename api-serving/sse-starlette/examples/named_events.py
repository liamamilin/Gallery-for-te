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
        yield ServerSentEvent(data='{"n":1}', event="progress")
        yield ServerSentEvent(data='{"ok":true}', event="result")
    app = build_app(handler)
    with TestClient(app) as client:
        text = client.get("/stream").text
    print(text)
    assert "event: progress" in text and "event: result" in text
    print("OK: 具名事件 progress/result")

if __name__ == "__main__":
    main()
