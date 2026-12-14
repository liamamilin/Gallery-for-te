"""ASGI lifespan：短生命周期 Server 触发 startup/shutdown。"""

import socket
import threading
import time
from contextlib import asynccontextmanager

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

EVENTS: list[str] = []


@asynccontextmanager
async def lifespan(app: Starlette):
    EVENTS.append("startup")
    app.state.marker = "ready"
    yield
    EVENTS.append("shutdown")


async def status(request):
    return JSONResponse({"marker": request.app.state.marker, "events": list(EVENTS)})


app = Starlette(lifespan=lifespan, routes=[Route("/status", status)])


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    EVENTS.clear()
    port = free_port()
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(200):
        if server.started:
            break
        time.sleep(0.01)
    r = httpx.get(f"http://127.0.0.1:{port}/status", timeout=2.0)
    print("during :", r.json())
    server.should_exit = True
    t.join(timeout=5)
    print("events :", EVENTS)


if __name__ == "__main__":
    main()
