#!/usr/bin/env python3
import json
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import build_app
from sse_starlette.sse import ServerSentEvent
from starlette.testclient import TestClient

def main():
    payload = {"delta": "答", "index": 0}
    async def handler(request):
        yield ServerSentEvent(data=json.dumps(payload, ensure_ascii=False), event="delta")
    text = TestClient(build_app(handler)).get("/stream").text
    print(text)
    assert '"delta": "答"' in text or '"delta":"答"' in text
    print("OK: JSON data 事件")

if __name__ == "__main__":
    main()
