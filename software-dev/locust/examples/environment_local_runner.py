"""Environment + LocalRunner：无 Web UI 编程启动并收集统计。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, task
from locust.env import Environment
from locust.stats import stats_printer


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"pong")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class BenchUser(HttpUser):
        wait_time = constant(0)

        @task
        def ping(self) -> None:
            self.client.get("/ping", name="/ping")

    env = Environment(user_classes=[BenchUser], host=host)
    runner = env.create_local_runner()
    # 可选：后台打印统计（短跑可忽略输出）
    gevent.spawn(stats_printer(env.stats))

    runner.start(user_count=3, spawn_rate=3)
    gevent.sleep(1.0)
    runner.quit()
    server.shutdown()

    total = env.stats.total
    print(
        f"users_started=3 requests={total.num_requests} "
        f"failures={total.num_failures} rps={total.total_rps:.1f}"
    )
    assert total.num_requests >= 3
    assert total.num_failures == 0
    print("PASS")


if __name__ == "__main__":
    main()
