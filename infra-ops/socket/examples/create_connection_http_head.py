#!/usr/bin/env python3
import socket
def main():
    try:
        with socket.create_connection(("example.com", 80), timeout=3) as s:
            s.sendall(b"HEAD / HTTP/1.1\r\nHost: example.com\r\nConnection: close\r\n\r\n")
            data = s.recv(200)
            print(data.decode(errors="replace").splitlines()[0])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
