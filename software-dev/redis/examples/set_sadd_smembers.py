"""redis-py：Set SADD / SMEMBERS。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    key = "gallery:demo:tags"
    r.delete(key)
    r.sadd(key, "a", "b", "a")
    members = r.smembers(key)
    print(members)
    assert members == {"a", "b"}
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
