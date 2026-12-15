#!/usr/bin/env python3
def main():
    import psutil, datetime
    bt = psutil.boot_time()
    print("boot_time=", bt, "iso=", datetime.datetime.fromtimestamp(bt).isoformat())
    assert bt > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
