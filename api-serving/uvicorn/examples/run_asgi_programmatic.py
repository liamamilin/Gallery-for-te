"""用 Config + Server 在线程内短生命周期启动 ASGI 并请求。"""

import socket
import threading
import time

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route


async def homepage(request):
    return JSONResponse({"served_by": "uvicorn", "ok": True})


app = Starlette(routes=[Route("/", homepage)])


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    port = free_port()
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(200):
        if server.started:
            break
        time.sleep(0.01)
    assert server.started, "server failed to start"
    r = httpx.get(f"http://127.0.0.1:{port}/", timeout=2.0)
    print("port   :", port)
    print("status :", r.status_code, r.json())
    server.should_exit = True
    t.join(timeout=5)
    print("stopped:", not t.is_alive())


if __name__ == "__main__":
    main()
