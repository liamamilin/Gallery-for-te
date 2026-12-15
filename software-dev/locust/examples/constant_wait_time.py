"""constant 等待：两次请求间隔约为设定 wait_time。"""
from __future__ import annotations

import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    stamps: list[float] = []

    def do_GET(self) -> None:
        _Handler.stamps.append(time.monotonic())
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    _Handler.stamps = []
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class PacedUser(HttpUser):
        wait_time = constant(0.4)

        @task
        def ping(self) -> None:
            self.client.get("/ping")

    env = Environment(user_classes=[PacedUser], host=host)
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.6)
    runner.quit()
    server.shutdown()

    stamps = _Handler.stamps
    print(f"count={len(stamps)} stamps={[round(s, 3) for s in stamps]}")
    assert len(stamps) >= 2
    gaps = [stamps[i + 1] - stamps[i] for i in range(len(stamps) - 1)]
    # constant(0.4) + 请求时间，允许抖动
    assert any(0.25 <= g <= 1.0 for g in gaps), gaps
    print(f"gaps={[round(g, 3) for g in gaps]}")
    print("PASS")


if __name__ == "__main__":
    main()
