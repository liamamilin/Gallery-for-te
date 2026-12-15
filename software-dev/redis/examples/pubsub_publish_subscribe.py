"""redis-py：Pub/Sub 订阅并发布一条消息。"""
from __future__ import annotations

import os
import threading
import time

import redis


def main() -> None:
    url = os.environ.get("REDIS_URL", "redis://127.0.0.1:6379/0")
    channel = "gallery:demo:bus"
    received: list[str] = []

    def reader() -> None:
        client = redis.StrictRedis.from_url(url, decode_responses=True)
        ps = client.pubsub(ignore_subscribe_messages=True)
        ps.subscribe(channel)
        for item in ps.listen():
            if item and item.get("type") == "message":
                received.append(item["data"])
                break
        ps.close()

    t = threading.Thread(target=reader, daemon=True)
    t.start()
    time.sleep(0.2)
    pub = redis.StrictRedis.from_url(url, decode_responses=True)
    pub.publish(channel, "hello-bus")
    t.join(timeout=3)
    print("msg", received[0] if received else None)
    assert received == ["hello-bus"]
    print("PASS")


if __name__ == "__main__":
    main()
