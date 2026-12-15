"""SequentialTaskSet：按声明顺序执行登录→下单→登出。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import gevent
from locust import HttpUser, SequentialTaskSet, constant, task
from locust.env import Environment


class _Handler(BaseHTTPRequestHandler):
    order: list[str] = []

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        _Handler.order.append(path)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    _Handler.order = []
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    host = f"http://127.0.0.1:{port}"

    class Checkout(SequentialTaskSet):
        @task
        def login(self) -> None:
            self.client.get("/login")

        @task
        def order(self) -> None:
            self.client.get("/order")

        @task
        def logout(self) -> None:
            self.client.get("/logout")
            self.interrupt(reschedule=False)

    class ShopUser(HttpUser):
        wait_time = constant(0)
        tasks = [Checkout]

    env = Environment(user_classes=[ShopUser], host=host)
    runner = env.create_local_runner()
    runner.start(1, spawn_rate=1)
    gevent.sleep(1.5)
    runner.quit()
    server.shutdown()

    print(f"order={_Handler.order}")
    # 至少出现一次完整 login→order→logout 前缀
    joined = " ".join(_Handler.order)
    assert "/login /order /logout" in joined
    print("PASS")


if __name__ == "__main__":
    main()
