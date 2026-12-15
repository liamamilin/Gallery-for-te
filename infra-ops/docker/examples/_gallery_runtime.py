#!/usr/bin/env python3
"""docker Gallery：导入探测；daemon 不可用时诚实 SKIP。"""
from __future__ import annotations
import sys


def docker_importable() -> tuple[bool, str]:
    try:
        import docker
        return True, getattr(docker, "__version__", "?")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def require_docker():
    ok, info = docker_importable()
    if not ok:
        print("SKIP: 无法 import docker")
        print("原因:", info)
        print("OK: 已诚实跳过（请 pip install -r requirements.txt）")
        sys.exit(0)
    return info


def try_client():
    """返回 (client_or_None, skip_reason)。不假装 ping 成功。"""
    require_docker()
    import docker
    try:
        client = docker.from_env()
    except Exception as e:
        return None, f"from_env 失败: {type(e).__name__}: {e}"
    try:
        client.ping()
        return client, None
    except Exception as e:
        try:
            client.close()
        except Exception:
            pass
        return None, f"daemon 不可用: {type(e).__name__}: {e}"
