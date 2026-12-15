"""add_subparsers：add / remove 子命令分发。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="tool")
    sub = p.add_subparsers(dest="cmd", required=True)
    add_p = sub.add_parser("add", help="添加项")
    add_p.add_argument("item")
    rm_p = sub.add_parser("remove", help="删除项")
    rm_p.add_argument("item")
    return p


def main() -> None:
    a = build_parser().parse_args(["add", "alpha"])
    b = build_parser().parse_args(["remove", "alpha"])
    assert a.cmd == "add" and a.item == "alpha"
    assert b.cmd == "remove" and b.item == "alpha"
    print(f"add={a.cmd}:{a.item} remove={b.cmd}:{b.item}")
    print("PASS")


if __name__ == "__main__":
    main()
