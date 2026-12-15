"""redis-py：Pipeline 批量 SET。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    k1, k2 = "gallery:demo:p1", "gallery:demo:p2"
    pipe = r.pipeline()
    pipe.set(k1, "v1")
    pipe.set(k2, "v2")
    results = pipe.execute()
    print(results)
    print(f"k1={r.get(k1)} k2={r.get(k2)}")
    assert results == [True, True]
    assert r.get(k1) == "v1" and r.get(k2) == "v2"
    r.delete(k1, k2)
    print("PASS")


if __name__ == "__main__":
    main()
