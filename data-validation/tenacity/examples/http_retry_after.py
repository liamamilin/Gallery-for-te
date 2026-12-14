"""遵守服务端 Retry-After：用 wait_exception 根据异常内容决定等待时长。

本机临时服务依次返回：429（Retry-After: 2）→ 503（无该头）→ 200。
真实服务的 Retry-After 以秒计；为让示例快速结束，把等待时间统一乘以 SCALE 缩放后再真睡。
"""

import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
import time

from tenacity import retry, retry_if_exception, stop_after_attempt, wait_exception

SCALE = 0.05  # 把服务端要求的秒数缩小 20 倍，仅为示例提速
hits = {"n": 0}
slept: list[float] = []


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        hits["n"] += 1
        if hits["n"] == 1:
            self.send_response(429)
            self.send_header("Retry-After", "2")
            self.end_headers()
        elif hits["n"] == 2:
            self.send_response(503)  # 没给 Retry-After
            self.end_headers()
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"done")

    def log_message(self, *args):
        pass


def retryable(exc: BaseException) -> bool:
    return isinstance(exc, urllib.error.HTTPError) and exc.code in (429, 503)


def wait_from_error(exc: BaseException) -> float:
    assert isinstance(exc, urllib.error.HTTPError)
    header = exc.headers.get("Retry-After")
    seconds = float(header) if header else 1.0  # 无头则默认 1 秒
    return seconds * SCALE


def recording_sleep(seconds: float) -> None:
    slept.append(round(seconds, 3))
    time.sleep(seconds)


@retry(
    retry=retry_if_exception(retryable),
    wait=wait_exception(wait_from_error),
    stop=stop_after_attempt(4),
    sleep=recording_sleep,
    reraise=True,
)
def call(url: str) -> str:
    with urllib.request.urlopen(url, timeout=2) as r:
        return r.read().decode()


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        out = call(f"http://127.0.0.1:{server.server_address[1]}/")
    finally:
        server.shutdown()
    print("响应:", out, "| 请求数:", hits["n"], "| 实际等待(缩放后):", slept)
    # 第1次 429 带 Retry-After:2 -> 0.1；第2次 503 无头 -> 1*0.05
    assert out == "done" and hits["n"] == 3 and slept == [0.1, 0.05], slept
    print("PASS")


if __name__ == "__main__":
    main()
