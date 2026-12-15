"""HttpUser：POST JSON 到本地服务并校验回显。"""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"
    payload = {"q": "负载", "n": 3}

    class ApiUser(HttpUser):
        wait_time = constant(0)

        @task
        def create(self) -> None:
            with self.client.post(
                "/echo",
                json=payload,
                catch_response=True,
                name="/echo",
            ) as resp:
                if resp.status_code != 200:
                    resp.failure(f"status={resp.status_code}")
                    return
                data = resp.json()
                if data != payload:
                    resp.failure(f"echo mismatch: {data}")
                else:
                    resp.success()

    env = Environment(user_classes=[ApiUser], host=host)
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.5)
    runner.quit()
    server.shutdown()

    print(f"payload={json.dumps(payload, ensure_ascii=False)}")
    print(f"requests={env.stats.total.num_requests} failures={env.stats.total.num_failures}")
    assert env.stats.total.num_requests >= 1
    assert env.stats.total.num_failures == 0
    print("PASS")


if __name__ == "__main__":
    main()
