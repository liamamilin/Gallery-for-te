#!/usr/bin/env python3
def main():
    from prefect import task
    @task
    def inc(x):
        return x + 1
    print("has_map=", hasattr(inc, "map"))
    assert hasattr(inc, "map")
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
