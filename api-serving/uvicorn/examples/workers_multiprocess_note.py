"""workers 说明：Config 可写 workers，但 Server.run() 单进程；多进程靠 CLI。"""

import uvicorn
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

async def ok(request):
    return PlainTextResponse("ok")


app = Starlette(routes=[Route("/", ok)])


def main() -> None:
    cfg_one = uvicorn.Config(app, host="127.0.0.1", port=8000, workers=1, log_level="info")
    cfg_many = uvicorn.Config(app, host="127.0.0.1", port=8000, workers=4, log_level="info")
    print("workers=1 ->", cfg_one.workers)
    print("workers=4 ->", cfg_many.workers)
    print("说明: uvicorn.Server(config).run() 始终在当前进程跑 1 个 worker。")
    print("多进程请用 CLI: uvicorn module:app --workers 4")
    print("或: uvicorn.run('module:app', workers=4) 由父进程再拉起子进程。")
    # 本案例故意不真正拉起 workers>1，避免 fork 与端口占用。


if __name__ == "__main__":
    main()
