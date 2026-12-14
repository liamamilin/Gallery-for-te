#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote
def square(x: int) -> int:
    return x * x

def main():
    ensure_ray()
    ref = square.remote(7)
    val = ray.get(ref)
    print("square(7)=", val)
    assert val == 49
    print("OK: remote task")

if __name__ == "__main__":
    main()
