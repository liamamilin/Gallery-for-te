#!/usr/bin/env python3
def main():
    import psutil, os
    path = "/" if os.name != "nt" else "C:\\"
    u = psutil.disk_usage(path)
    print("path=", path, "total=", u.total, "used=", u.used, "percent=", u.percent)
    assert u.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
