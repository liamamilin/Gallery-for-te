#!/usr/bin/env python3
"""用 uvicorn 线程 + httpx 流式消费（更接近真实客户端）。"""
import asyncio
import socket
import threading
import time
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sse_starlette.sse import EventSourceResponse, ServerSentEvent
from starlette.applications import Starlette
from starlette.routing import Route
import uvicorn
import httpx


async def gen(request):
    for i in range(3):
        yield ServerSentEvent(data=str(i), id=str(i))
        await asyncio.sleep(0.01)


async def endpoint(request):
    return EventSourceResponse(gen(request))


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main():
    app = Starlette(routes=[Route("/stream", endpoint)])
    port = free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    url = f"http://127.0.0.1:{port}/stream"
    for _ in range(80):
        try:
            r = httpx.get(url, timeout=0.3)
            if r.status_code == 200:
                break
        except Exception:
            time.sleep(0.05)
    chunks = []
    with httpx.stream("GET", url, timeout=5.0) as resp:
        for line in resp.iter_lines():
            if line:
                chunks.append(line)
            if len(chunks) > 15:
                break
    server.should_exit = True
    print("port=", port)
    print("chunks=", chunks[:10])
    assert any(str(c).startswith("data:") for c in chunks)
    print("OK: httpx 流式消费 SSE")


if __name__ == "__main__":
    main()
