#!/usr/bin/env python3
def main():
    import psutil
    p = psutil.Process()
    mi = p.memory_info()
    print("pid=", p.pid, "rss=", mi.rss, "vms=", mi.vms)
    assert mi.rss > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
