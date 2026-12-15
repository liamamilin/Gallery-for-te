#!/usr/bin/env python3
import socket
def main():
    s = socket.socket()
    s.settimeout(0.3)
    try:
        s.connect(("127.0.0.1", 1))  # usually closed
        print("unexpected connect")
    except (TimeoutError, socket.timeout, ConnectionRefusedError, OSError) as e:
        print("expected:", type(e).__name__, e)
    finally:
        s.close()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
