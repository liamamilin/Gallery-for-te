"""位置参数 + 可选参数。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="demo")
    p.add_argument("name", help="用户名")
    p.add_argument("-c", "--count", type=int, default=1, help="重复次数")
    return p


def main() -> None:
    ns = build_parser().parse_args(["Ada", "--count", "3"])
    assert ns.name == "Ada" and ns.count == 3
    print(f"name={ns.name} count={ns.count}")
    print("PASS")


if __name__ == "__main__":
    main()
