#!/usr/bin/env python3
import socket, threading
def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    srv.bind(("127.0.0.1", 0))
    host, port = srv.getsockname()
    def serve():
        data, addr = srv.recvfrom(1024)
        srv.sendto(b"udp-ok:" + data, addr)
    threading.Thread(target=serve, daemon=True).start()
    cli = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    cli.settimeout(2)
    cli.sendto(b"hi", (host, port))
    print(cli.recvfrom(1024)[0])
    cli.close(); srv.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
