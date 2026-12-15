#!/usr/bin/env python3
def main():
    import psutil
    c = psutil.disk_io_counters()
    if c is None:
        print("SKIP: disk_io_counters unavailable")
        return 0
    print("read_bytes=", c.read_bytes, "write_bytes=", c.write_bytes)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
