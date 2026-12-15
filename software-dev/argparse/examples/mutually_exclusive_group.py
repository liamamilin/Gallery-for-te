"""互斥组：--json 与 --plain 不能同时出现。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--json", action="store_true")
    g.add_argument("--plain", action="store_true")
    return p


def main() -> None:
    a = build_parser().parse_args(["--json"])
    assert a.json and not a.plain
    try:
        build_parser().parse_args(["--json", "--plain"])
        raise AssertionError("should reject both")
    except SystemExit as e:
        assert e.code == 2
    print(f"json={a.json} plain={a.plain}")
    print("PASS")


if __name__ == "__main__":
    main()
