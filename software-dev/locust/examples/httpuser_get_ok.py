"""HttpUser：对本地 http.server 发 GET，期望 200。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"hello")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class WebsiteUser(HttpUser):
        wait_time = constant(0)

        @task
        def index(self) -> None:
            with self.client.get("/", catch_response=True) as resp:
                if resp.status_code != 200:
                    resp.failure(f"status={resp.status_code}")
                else:
                    resp.success()

    env = Environment(user_classes=[WebsiteUser], host=host)
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.5)
    runner.quit()
    server.shutdown()

    total = env.stats.total.num_requests
    fails = env.stats.total.num_failures
    print(f"host={host} requests={total} failures={fails}")
    assert total >= 1 and fails == 0
    print("PASS")


if __name__ == "__main__":
    main()
