#!/usr/bin/env python3
"""Celery Gallery：探测 broker；不可用则诚实 SKIP。"""
from __future__ import annotations

import os
import socket
import sys


def broker_url() -> str:
    return os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")


def broker_reachable(url: str | None = None, timeout: float = 0.4) -> tuple[bool, str]:
    url = url or broker_url()
    # 仅做 TCP 探测，不假装 Celery 投递成功
    if url.startswith("redis://"):
        host_port = url[len("redis://") :].split("/")[0]
        host, _, port_s = host_port.partition(":")
        port = int(port_s or "6379")
    elif url.startswith("amqp://") or url.startswith("pyamqp://"):
        rest = url.split("://", 1)[1]
        host_port = rest.split("@")[-1].split("/")[0]
        host, _, port_s = host_port.partition(":")
        port = int(port_s or "5672")
    else:
        return False, f"unsupported broker scheme in {url!r}"
    try:
        with socket.create_connection((host or "127.0.0.1", port), timeout=timeout):
            return True, f"{host}:{port} open"
    except OSError as e:
        return False, f"{type(e).__name__}: {e}"


def require_broker_or_skip():
    ok, info = broker_reachable()
    if not ok:
        print("SKIP: broker 不可达，不做假成功")
        print("broker_url=", broker_url())
        print("reason=", info)
        print("需要: Redis 或 RabbitMQ，并设置 CELERY_BROKER_URL")
        print("OK: 已诚实 SKIP（verification=unverified for broker cases）")
        sys.exit(0)
    return info
