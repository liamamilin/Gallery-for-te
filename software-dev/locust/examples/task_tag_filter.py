"""@tag：Environment.tags 只跑带指定标签的任务。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, constant, tag, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    hits: dict[str, int] = {}

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        _Handler.hits[path] = _Handler.hits.get(path, 0) + 1
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    _Handler.hits = {}
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class TaggedUser(HttpUser):
        wait_time = constant(0)

        @tag("read")
        @task
        def read(self) -> None:
            self.client.get("/read")

        @tag("write")
        @task
        def write(self) -> None:
            self.client.get("/write")

    env = Environment(user_classes=[TaggedUser], host=host, tags=["read"])
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.5)
    runner.quit()
    server.shutdown()

    print(f"hits={dict(_Handler.hits)}")
    assert _Handler.hits.get("/read", 0) >= 1
    assert _Handler.hits.get("/write", 0) == 0
    print("PASS")


if __name__ == "__main__":
    main()
