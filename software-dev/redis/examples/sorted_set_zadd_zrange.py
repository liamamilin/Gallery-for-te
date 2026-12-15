"""redis-py：Sorted Set ZADD / ZRANGE。"""
from __future__ import annotations

import os

import redis


def main() -> None:
    r = redis.StrictRedis.from_url(os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0"), decode_responses=True)
    key = "gallery:demo:leaderboard"
    r.delete(key)
    r.zadd(key, {"alice": 20, "bob": 10})
    rows = r.zrange(key, 0, -1, withscores=True)
    print(rows)
    assert rows == [("bob", 10.0), ("alice", 20.0)]
    r.delete(key)
    print("PASS")


if __name__ == "__main__":
    main()
