#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote
class Counter:
    def __init__(self):
        self.n = 0
    def inc(self, k=1):
        self.n += k
        return self.n
    def value(self):
        return self.n

def main():
    ensure_ray()
    c = Counter.remote()
    ray.get(c.inc.remote(3))
    ray.get(c.inc.remote(2))
    v = ray.get(c.value.remote())
    print("value=", v)
    assert v == 5
    print("OK: Actor counter")

if __name__ == "__main__":
    main()
