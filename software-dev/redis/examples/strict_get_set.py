"""redis-py：StrictRedis SET/GET。需 Redis Server。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")
    r = redis.StrictRedis.from_url(url, decode_responses=True)
    key = "gallery:demo:greeting"
    r.set(key, "hello")
    val = r.get(key)
    print(val)
    assert val == "hello"
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
