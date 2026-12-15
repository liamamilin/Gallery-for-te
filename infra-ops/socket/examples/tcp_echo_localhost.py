#!/usr/bin/env python3
import socket, threading
def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    host, port = srv.getsockname()
    srv.listen(1)
    def serve():
        conn, _ = srv.accept()
        with conn:
            data = conn.recv(1024)
            conn.sendall(b"PONG:" + data)
    t = threading.Thread(target=serve, daemon=True)
    t.start()
    with socket.create_connection((host, port), timeout=2) as c:
        c.sendall(b"ping")
        print(c.recv(1024).decode())
    srv.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
