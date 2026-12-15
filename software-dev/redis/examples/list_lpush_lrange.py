"""redis-py：List LPUSH / LRANGE。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    key = "gallery:demo:queue"
    r.delete(key)
    r.lpush(key, "a", "b", "c")
    items = r.lrange(key, 0, -1)
    print(items)
    assert items == ["c", "b", "a"]
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
