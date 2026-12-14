#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

def main():
    ensure_ray()
    payload = {"msg": "你好", "n": 42}
    ref = ray.put(payload)
    got = ray.get(ref)
    print("got=", got)
    assert got["msg"] == "你好"
    print("OK: ray.put / ray.get")

if __name__ == "__main__":
    main()
