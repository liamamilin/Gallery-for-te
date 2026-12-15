#!/usr/bin/env python3
"""graphviz Gallery：探测 Python 包与系统 dot。"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES_OUT = ROOT / "fixtures" / "out"


def graphviz_importable() -> tuple[bool, str]:
    try:
        import graphviz

        return True, getattr(graphviz, "__version__", "?")
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def dot_available() -> tuple[bool, str]:
    path = shutil.which("dot")
    if path:
        return True, path
    return False, "dot not found in PATH（brew install graphviz / apt install graphviz）"


def require_graphviz_pkg() -> str:
    ok, info = graphviz_importable()
    if not ok:
        print("SKIP: 无法 import graphviz")
        print("原因:", info)
        print("OK: 已诚实 SKIP")
        sys.exit(0)
    return info


def require_dot() -> str:
    require_graphviz_pkg()
    ok, info = dot_available()
    if not ok:
        print("SKIP: 系统未安装 Graphviz（找不到 dot）")
        print("原因:", info)
        print("OK: 已诚实 SKIP（未伪造成功渲染）")
        sys.exit(0)
    return info


def ensure_out_dir() -> Path:
    FIXTURES_OUT.mkdir(parents=True, exist_ok=True)
    return FIXTURES_OUT
