"""LoadTestShape：两阶段用户数爬升后归零。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, LoadTestShape, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *_args) -> None:
        pass


class StagesShape(LoadTestShape):
    """tick 返回 (user_count, spawn_rate) 或 None 结束。"""

    stages = [
        {"duration": 1, "users": 2, "spawn_rate": 2},
        {"duration": 2, "users": 4, "spawn_rate": 2},
    ]

    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
        return None


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class ShapeUser(HttpUser):
        wait_time = constant(0.1)

        @task
        def ping(self) -> None:
            self.client.get("/")

    shape = StagesShape()
    env = Environment(user_classes=[ShapeUser], shape_class=shape, host=host)
    # shape 需要绑定 environment
    shape.runner = None
    runner = env.create_local_runner()
    # Locust 2.x：通过 runner 启动 shape
    env.shape_class = shape
    runner.start_shape()
    # 等到 shape 结束
    deadline = gevent.get_hub().loop.now() + 5.0
    while runner.user_count > 0 or runner.state != "stopped":
        if gevent.get_hub().loop.now() > deadline:
            break
        gevent.sleep(0.2)
        # shape 结束后 runner 可能仍在
        if env.stats.total.num_requests >= 1 and runner.state in ("stopping", "stopped"):
            break
    gevent.sleep(0.5)
    if runner.state != "stopped":
        runner.quit()
    server.shutdown()

    print(f"requests={env.stats.total.num_requests} final_users={runner.user_count}")
    assert env.stats.total.num_requests >= 1
    print("PASS")


if __name__ == "__main__":
    main()
