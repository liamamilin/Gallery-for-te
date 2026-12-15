#!/usr/bin/env python3
"""无 broker 时诚实 SKIP；禁用 eager，不伪装 worker 成功。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import broker_reachable, broker_url, require_broker_or_skip


def main() -> int:
    ok, info = broker_reachable()
    print("broker_url=", broker_url())
    print("reachable=", ok)
    print("info=", info)
    # 缺 Redis/RabbitMQ：exit 0 SKIP（verification=unverified）
    require_broker_or_skip()
    print("NOTE: TCP 可达 ≠ Celery worker 已验证；本案例不投递任务")
    print("OK: broker probe only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
