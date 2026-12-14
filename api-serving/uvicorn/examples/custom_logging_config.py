"""自定义 logging dictConfig 交给 uvicorn.Config。"""

import logging
import socket
import threading
import time

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

LOG_FORMAT = "%(levelname)s %(name)s :: %(message)s"

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {"format": LOG_FORMAT},
        "access": {"format": LOG_FORMAT},
    },
    "handlers": {
        "default": {
            "formatter": "default",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stderr",
        },
        "access": {
            "formatter": "access",
            "class": "logging.StreamHandler",
            "stream": "ext://sys.stdout",
        },
    },
    "loggers": {
        "uvicorn": {"handlers": ["default"], "level": "INFO", "propagate": False},
        "uvicorn.error": {"handlers": ["default"], "level": "INFO", "propagate": False},
        "uvicorn.access": {"handlers": ["access"], "level": "INFO", "propagate": False},
        "gallery": {"handlers": ["default"], "level": "INFO", "propagate": False},
    },
}


async def logged(request):
    return PlainTextResponse("logged")


app = Starlette(routes=[Route("/", logged)])


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> None:
    port = free_port()
    config = uvicorn.Config(
        app,
        host="127.0.0.1",
        port=port,
        log_config=LOGGING_CONFIG,
        log_level="info",
    )
    server = uvicorn.Server(config)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(200):
        if server.started:
            break
        time.sleep(0.01)
    logging.getLogger("gallery").info("custom logger works on port %s", port)
    r = httpx.get(f"http://127.0.0.1:{port}/", timeout=2.0)
    print("response:", r.status_code, r.text)
    print("log_config keys:", sorted(LOGGING_CONFIG["loggers"]))
    server.should_exit = True
    t.join(timeout=5)


if __name__ == "__main__":
    main()
