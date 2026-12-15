"""redis-py：Hash HSET / HGETALL。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    key = "gallery:demo:user:1"
    r.delete(key)
    r.hset(key, mapping={"name": "Ada", "role": "admin"})
    data = r.hgetall(key)
    print(data)
    assert data == {"name": "Ada", "role": "admin"}
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
