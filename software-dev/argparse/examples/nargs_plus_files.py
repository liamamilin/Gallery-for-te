"""nargs='+' 收集一个或多个文件名。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("files", nargs="+", help="输入文件")
    p.add_argument("-v", "--verbose", action="store_true")
    return p


def main() -> None:
    ns = build_parser().parse_args(["a.txt", "b.txt", "-v"])
    assert ns.files == ["a.txt", "b.txt"] and ns.verbose is True
    print(f"files={ns.files} verbose={ns.verbose}")
    print("PASS")


if __name__ == "__main__":
    main()
