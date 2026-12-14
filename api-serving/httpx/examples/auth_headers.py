"""认证头：Authorization Bearer 与自定义头一并发送。"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        payload = {
            "authorization": self.headers.get("Authorization", ""),
            "x_request_id": self.headers.get("X-Request-Id", ""),
        }
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:  # noqa: A003
        return


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    host, port = server.server_address
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    headers = {
        "Authorization": "Bearer tok_abc",
        "X-Request-Id": "req-1",
    }
    try:
        with httpx.Client(
            base_url=f"http://{host}:{port}", headers=headers, timeout=2.0
        ) as client:
            r = client.get("/whoami")
        print("status:", r.status_code)
        print("echo  :", r.json())
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
