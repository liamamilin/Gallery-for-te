"""redis-py：EXPIRE / TTL。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    key = "gallery:demo:ttl"
    r.set(key, "temp")
    assert r.expire(key, 60) is True
    ttl = r.ttl(key)
    print(f"ttl={ttl}")
    assert 1 <= ttl <= 60
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
