"""工厂应用字符串：'module:factory' + factory=True 延迟创建 app。"""

import socket
import threading
import time

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route


def create_app() -> Starlette:
    async def hello(request):
        return JSONResponse({"factory": True, "name": "create_app"})

    return Starlette(routes=[Route("/", hello)])


# 供 "module:attribute" 导入；本文件作为脚本运行时用显式 factory 调用。
app_factory = create_app


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    port = free_port()
    # 编程式：直接把可调用对象交给 Config，并声明 factory=True
    config = uvicorn.Config(
        create_app,
        factory=True,
        host="127.0.0.1",
        port=port,
        log_level="warning",
    )
    print("factory flag:", config.factory)
    print("app target  :", config.app)
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(200):
        if server.started:
            break
        time.sleep(0.01)
    r = httpx.get(f"http://127.0.0.1:{port}/", timeout=2.0)
    print("response    :", r.status_code, r.json())
    print("CLI 等价    : uvicorn path.to.module:create_app --factory")
    server.should_exit = True
    t.join(timeout=5)


if __name__ == "__main__":
    main()
