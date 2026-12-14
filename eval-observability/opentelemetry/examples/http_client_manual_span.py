#!/usr/bin/env python3
"""对一次本地 HTTP GET 手工包一层 CLIENT span（不强制装 instrument 包）。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import setup_tracer
from opentelemetry.trace import SpanKind, Status, StatusCode
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading
import urllib.request

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")
    def log_message(self, *args):
        pass

def main():
    tracer, provider = setup_tracer()
    srv = HTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.handle_request, daemon=True)
    t.start()
    url = f"http://127.0.0.1:{port}/health"
    with tracer.start_as_current_span("HTTP GET", kind=SpanKind.CLIENT) as span:
        span.set_attribute("http.url", url)
        span.set_attribute("http.method", "GET")
        with urllib.request.urlopen(url, timeout=2) as resp:
            body = resp.read().decode()
            span.set_attribute("http.status_code", resp.status)
            span.set_status(Status(StatusCode.OK))
        print("body=", body)
    provider.force_flush()
    srv.server_close()
    print("OK: HTTP CLIENT span")

if __name__ == "__main__":
    main()
