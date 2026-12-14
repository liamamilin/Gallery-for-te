#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import ensure_ray
import ray

def main():
    ensure_ray()
    print("initialized=", ray.is_initialized())
    print("nodes=", len(ray.nodes()))
    assert ray.is_initialized()
    print("OK: ray.init 本地集群")

if __name__ == "__main__":
    main()
