#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    v = s.getsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR)
    print("SO_REUSEADDR=", v)
    s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
