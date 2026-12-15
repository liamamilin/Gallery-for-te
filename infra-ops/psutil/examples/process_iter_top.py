#!/usr/bin/env python3
def main():
    import psutil
    n = 0
    for p in psutil.process_iter(attrs=["pid", "name"]):
        print("pid=", p.info["pid"], "name=", p.info.get("name"))
        n += 1
        if n >= 5:
            break
    assert n > 0
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
