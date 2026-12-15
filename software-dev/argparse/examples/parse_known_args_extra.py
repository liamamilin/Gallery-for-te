"""parse_known_args：保留未识别参数供下游使用。"""
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--mode", default="fast")
    return p


def main() -> None:
    ns, unknown = build_parser().parse_known_args(["--mode", "safe", "--extra", "1", "file.bin"])
    assert ns.mode == "safe"
    assert unknown == ["--extra", "1", "file.bin"]
    print(f"mode={ns.mode} unknown={unknown}")
    print("PASS")


if __name__ == "__main__":
    main()
