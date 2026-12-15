#!/usr/bin/env python3
import socket
import tempfile
import threading
from pathlib import Path


def main():
    if not hasattr(socket, "AF_UNIX"):
        print("SKIP: AF_UNIX unsupported")
        return 0
    path = Path(tempfile.mkdtemp()) / "s.sock"
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        srv.bind(str(path))
    except OSError as e:
        print("SKIP: AF_UNIX bind failed:", type(e).__name__, e)
        srv.close()
        return 0
    srv.listen(1)

    def serve():
        c, _ = srv.accept()
        with c:
            c.sendall(b"unix-ok")

    threading.Thread(target=serve, daemon=True).start()
    cli = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    cli.connect(str(path))
    print(cli.recv(64))
    cli.close()
    srv.close()
    try:
        path.unlink()
    except OSError:
        pass
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
