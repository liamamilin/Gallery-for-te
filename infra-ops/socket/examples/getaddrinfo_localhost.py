#!/usr/bin/env python3
import socket
def main():
    infos = socket.getaddrinfo("localhost", 80, type=socket.SOCK_STREAM)
    for fam, typ, proto, canon, sockaddr in infos[:5]:
        print("family=", fam, "sockaddr=", sockaddr)
    assert infos
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
