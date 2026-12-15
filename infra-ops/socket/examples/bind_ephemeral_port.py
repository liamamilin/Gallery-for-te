#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    host, port = s.getsockname()
    print("bound=", host, port)
    assert port > 0
    s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
