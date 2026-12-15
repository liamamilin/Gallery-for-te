"""route：拦截本地服务 /api/ping 并返回 mock JSON。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from playwright.sync_api import Route, sync_playwright


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/" or self.path.startswith("/index"):
            body = b"""<!doctype html><body>
            <script>
              fetch('/api/ping').then(r => r.json()).then(d => {
                document.body.dataset.pong = d.msg;
              });
            </script></body>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{port}"

    def handle(route: Route) -> None:
        route.fulfill(
            status=200,
            content_type="application/json",
            body='{"msg":"pong"}',
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.route("**/api/ping", handle)
        page.goto(origin + "/")
        page.wait_for_function("() => document.body.dataset.pong === 'pong'")
        msg = page.evaluate("() => document.body.dataset.pong")
        browser.close()
    server.shutdown()
    print(f"msg={msg!r}")
    assert msg == "pong"
    print("PASS")


if __name__ == "__main__":
    main()
