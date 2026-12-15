"""BrowserContext：对本地源写入 Cookie 并读回。"""
from __future__ import annotations

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from playwright.sync_api import sync_playwright


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(b"<html><body>ok</body></html>")

    def log_message(self, *_args) -> None:
        pass


def main() -> None:
    server = HTTPServer(("127.0.0.1", 0), _Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{port}"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        context.add_cookies(
            [
                {
                    "name": "session",
                    "value": "abc123",
                    "url": origin + "/",
                }
            ]
        )
        page = context.new_page()
        page.goto(origin + "/")
        cookies = context.cookies(origin + "/")
        browser.close()
    server.shutdown()
    names = {c["name"]: c["value"] for c in cookies}
    print(f"cookies={names}")
    assert names.get("session") == "abc123"
    print("PASS")


if __name__ == "__main__":
    main()
