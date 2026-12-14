"""HTTPS/自签：生成临时证书并验证 Config 的 ssl_* 字段；短跑 TLS 请求。"""

import socket
import ssl
import subprocess
import tempfile
import threading
import time
from pathlib import Path

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

async def root(request):
    return JSONResponse({"tls": True})


app = Starlette(routes=[Route("/", root)])


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def make_self_signed(dir_path: Path) -> tuple[Path, Path]:
    key = dir_path / "key.pem"
    cert = dir_path / "cert.pem"
    # 使用本机 openssl；仅演示，勿用于生产。
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-keyout",
            str(key),
            "-out",
            str(cert),
            "-days",
            "1",
            "-nodes",
            "-subj",
            "/CN=localhost",
        ],
        check=True,
        capture_output=True,
    )
    return key, cert


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        key, cert = make_self_signed(Path(tmp))
        port = free_port()
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=port,
            ssl_keyfile=str(key),
            ssl_certfile=str(cert),
            log_level="warning",
        )
        print("ssl_keyfile :", Path(config.ssl_keyfile).name)
        print("ssl_certfile:", Path(config.ssl_certfile).name)
        server = uvicorn.Server(config)
        t = threading.Thread(target=server.run, daemon=True)
        t.start()
        for _ in range(300):
            if server.started:
                break
            time.sleep(0.01)
        # 自签证书需关闭校验；生产应使用受信任证书。
        r = httpx.get(f"https://127.0.0.1:{port}/", verify=False, timeout=3.0)
        print("https status:", r.status_code, r.json())
        server.should_exit = True
        t.join(timeout=5)
        print("note: 自签仅适合本地/实验；浏览器与默认 httpx 都会报警。")


if __name__ == "__main__":
    main()
