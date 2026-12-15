"""redis-py：scan_iter 按模式遍历键。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    prefix = "gallery:demo:scan:"
    keys = [f"{prefix}{i}" for i in range(3)]
    for k in keys:
        r.set(k, "1")
    found = sorted(r.scan_iter(match=f"{prefix}*"))
    print(f"n={len(found)}")
    assert found == sorted(keys)
    r.delete(*keys)
    print("PASS")


if __name__ == "__main__":
    main()
