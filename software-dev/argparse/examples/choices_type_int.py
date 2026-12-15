"""choices 限制枚举值，type=int 转换。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--level", choices=["debug", "info", "warn"], default="info")
    p.add_argument("--workers", type=int, default=1)
    return p


def main() -> None:
    ns = build_parser().parse_args(["--level", "warn", "--workers", "4"])
    assert ns.level == "warn" and ns.workers == 4 and isinstance(ns.workers, int)
    try:
        build_parser().parse_args(["--level", "trace"])
        raise AssertionError("should reject")
    except SystemExit as e:
        assert e.code == 2
    print(f"level={ns.level} workers={ns.workers}")
    print("PASS")


if __name__ == "__main__":
    main()
