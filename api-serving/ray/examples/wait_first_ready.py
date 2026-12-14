#!/usr/bin/env python3
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote
def slow(x, delay):
    time.sleep(delay)
    return x

def main():
    ensure_ray()
    refs = [slow.remote("fast", 0.05), slow.remote("slow", 0.5)]
    ready, pending = ray.wait(refs, num_returns=1, timeout=2.0)
    print("ready=", ray.get(ready), "pending_count=", len(pending))
    assert ray.get(ready)[0] == "fast"
    ray.get(pending)
    print("OK: ray.wait 先取就绪")

if __name__ == "__main__":
    main()
