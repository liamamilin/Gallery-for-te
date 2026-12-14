#!/usr/bin/env python3
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote
def sleepy():
    time.sleep(10)
    return "done"

def main():
    ensure_ray()
    ref = sleepy.remote()
    ok = ray.cancel(ref, force=True)
    print("cancel_returned=", ok)
    try:
        ray.get(ref, timeout=2)
        print("UNEXPECTED: got value")
        raise SystemExit(1)
    except Exception as e:
        print("expected_error=", type(e).__name__)
    print("OK: cancel pending task")

if __name__ == "__main__":
    main()
