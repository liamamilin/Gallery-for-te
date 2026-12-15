#!/usr/bin/env python3
def main():
    import psutil
    v = psutil.cpu_percent(interval=0.1)
    print("cpu_percent=", v)
    assert isinstance(v, float)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
