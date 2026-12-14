"""真实 HTTP 抖动：本机起一个临时服务，前 2 次返回 503，第 3 次返回 200，用 urllib + tenacity 重试。

不依赖外网，不依赖第三方 HTTP 库，真实走 127.0.0.1 的 socket。
"""

import json
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer

from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

hits = {"n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        hits["n"] += 1
        if self.path == "/bad":
            self.send_response(404)
            self.end_headers()
            return
        if hits["n"] <= 2:
            self.send_response(503)
            self.end_headers()
            return
        body = json.dumps({"status": "ok", "hit": hits["n"]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # 静音
        pass


def is_retryable(exc: BaseException) -> bool:
    """5xx 与连接层错误重试；4xx 不重试。"""
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code >= 500
    return isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError))


waits: list[float] = []


def recording_sleep(seconds: float) -> None:
    waits.append(seconds)
    time.sleep(seconds)  # 真睡，同时记录


@retry(
    retry=retry_if_exception(is_retryable),
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=0.05, max=0.5),
    sleep=recording_sleep,
    reraise=True,
)
def get_json(url: str) -> dict:
    with urllib.request.urlopen(url, timeout=2) as resp:
        return json.loads(resp.read())


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    try:
        print("== 503, 503, 200 ==")
        data = get_json(f"{base}/ok")
        print("响应:", data, "| 服务端收到请求数:", hits["n"], "| 等待:", waits)
        assert data["status"] == "ok" and hits["n"] == 3 and waits == [0.05, 0.1]

        print("== 404 不重试 ==")
        hits["n"] = 0
        try:
            get_json(f"{base}/bad")
        except urllib.error.HTTPError as exc:
            print("HTTPError", exc.code, "| 服务端收到请求数:", hits["n"])
            assert exc.code == 404 and hits["n"] == 1
    finally:
        server.shutdown()
    print("PASS")


if __name__ == "__main__":
    main()
