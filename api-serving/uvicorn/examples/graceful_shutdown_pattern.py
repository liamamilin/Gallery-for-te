"""优雅关闭：请求处理中设置 should_exit，等待当前响应完成再停。"""

import socket
import threading
import time

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

STATE = {"inflight": 0, "finished": 0}


async def work(request):
    import asyncio

    STATE["inflight"] += 1
    await asyncio.sleep(0.15)
    STATE["inflight"] -= 1
    STATE["finished"] += 1
    return JSONResponse({"finished": STATE["finished"]})


app = Starlette(routes=[Route("/work", work)])


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    STATE["inflight"] = 0
    STATE["finished"] = 0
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

    def call():
        return httpx.get(f"http://127.0.0.1:{port}/work", timeout=2.0)

    worker = threading.Thread(target=call)
    worker.start()
    time.sleep(0.05)
    print("signal should_exit while request in flight")
    server.should_exit = True
    worker.join(timeout=3)
    t.join(timeout=5)
    print("finished requests:", STATE["finished"])
    print("thread alive    :", t.is_alive())
    print("pattern: 生产环境用 SIGTERM；库内短跑用 server.should_exit=True")


if __name__ == "__main__":
    main()
