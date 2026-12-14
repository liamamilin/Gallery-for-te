#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

@ray.remote(num_cpus=0.5)
def light(x):
    return x * 2

def main():
    ensure_ray()
    vals = ray.get([light.remote(i) for i in range(4)])
    print("vals=", vals)
    assert vals == [0, 2, 4, 6]
    print("OK: num_cpus 资源提示")

if __name__ == "__main__":
    main()
