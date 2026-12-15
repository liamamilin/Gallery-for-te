#!/usr/bin/env python3
"""Prefect Gallery：探测 import；不可用则诚实 SKIP。"""
from __future__ import annotations

import sys


def prefect_importable() -> tuple[bool, str]:
    try:
        import prefect

        return True, getattr(prefect, "__version__", "?")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def require_prefect():
    ok, info = prefect_importable()
    if not ok:
        print("SKIP: 无法 import prefect")
        print("原因:", info)
        print("需要: pip install -r requirements.txt")
        print("OK: 已诚实 SKIP（不伪造 cloud/server）")
        sys.exit(0)
    return info
