#!/usr/bin/env python3
def main():
    import psutil
    c = psutil.net_io_counters()
    print("bytes_sent=", c.bytes_sent, "bytes_recv=", c.bytes_recv)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
