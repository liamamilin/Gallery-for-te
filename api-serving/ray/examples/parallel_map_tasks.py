#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote
def heavy(x: int) -> int:
    return x + 1

def main():
    ensure_ray()
    refs = [heavy.remote(i) for i in range(8)]
    out = ray.get(refs)
    print("out=", out)
    assert out == list(range(1, 9))
    print("OK: parallel map tasks")

if __name__ == "__main__":
    main()
