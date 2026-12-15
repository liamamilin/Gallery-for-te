"""catch_response：业务失败时手动 mark failure。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok": false, "err": "quota"}')

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class CheckUser(HttpUser):
        wait_time = constant(0)

        @task
        def check(self) -> None:
            with self.client.get("/status", catch_response=True, name="/status") as resp:
                data = resp.json()
                if not data.get("ok"):
                    resp.failure(data.get("err", "not ok"))
                else:
                    resp.success()

    env = Environment(user_classes=[CheckUser], host=host)
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.2)
    runner.quit()
    server.shutdown()

    fails = env.stats.total.num_failures
    print(f"requests={env.stats.total.num_requests} failures={fails}")
    assert env.stats.total.num_requests >= 1
    assert fails >= 1  # 业务失败被计入 failure
    print("PASS")


if __name__ == "__main__":
    main()
