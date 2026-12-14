"""同步 Client GET：对本机短生命周期 HTTP 服务取 JSON。"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        body = json.dumps({"hello": "httpx", "path": self.path}).encode()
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
    try:
        with httpx.Client(base_url=f"http://{host}:{port}", timeout=2.0) as client:
            r = client.get("/api/hello")
        print("status:", r.status_code)
        print("json  :", r.json())
        print("header content-type:", r.headers["content-type"])
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
