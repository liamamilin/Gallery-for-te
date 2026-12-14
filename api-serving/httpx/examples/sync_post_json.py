"""同步 Client POST JSON：对本机 HTTP 服务发送 body 并读取回显。"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        payload = json.loads(raw.decode())
        body = json.dumps({"id": 7, "echo": payload}).encode()
        self.send_response(201)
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
    try:
        with httpx.Client(base_url=f"http://{host}:{port}", timeout=2.0) as client:
            r = client.post("/items", json={"name": "pen", "qty": 2})
        print("status:", r.status_code)
        print("json  :", r.json())
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
