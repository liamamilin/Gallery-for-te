#!/usr/bin/env python3
def main():
    import psutil
    m = psutil.virtual_memory()
    print("total=", m.total, "available=", m.available, "percent=", m.percent)
    assert m.total > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
