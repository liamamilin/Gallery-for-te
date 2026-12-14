"""reload 说明：热重载适合开发 CLI；Server.run() 不负责监督子进程。"""

import uvicorn
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

async def root(request):
    return PlainTextResponse("dev")


app = Starlette(routes=[Route("/", root)])


def main() -> None:
    cfg = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=8000,
        reload=True,
        reload_dirs=["."],
        log_level="info",
    )
    print("reload      :", cfg.reload)
    print("reload_dirs :", cfg.reload_dirs)
    print("说明: Config(reload=True) 主要给 CLI/uvicorn.run 的监督进程使用。")
    print("直接 Server(config).run() 时不要依赖 reload（不会监视文件）。")
    print("开发推荐: uvicorn module:app --reload --port 8000")
    # 不真正启用 reload，避免拉起额外监督进程。


if __name__ == "__main__":
    main()
