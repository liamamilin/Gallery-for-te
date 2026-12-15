"""从环境变量读取默认值。"""
from __future__ import annotations

import argparse
import os


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--token",
        default=os.environ.get("DEMO_TOKEN", "unset"),
        help="API token（默认读 DEMO_TOKEN）",
    )
    p.add_argument("--region", default=os.environ.get("DEMO_REGION", "cn"))
    return p


def main() -> None:
    os.environ["DEMO_TOKEN"] = "secret-1"
    os.environ["DEMO_REGION"] = "us"
    ns = build_parser().parse_args([])
    assert ns.token == "secret-1" and ns.region == "us"
    ns2 = build_parser().parse_args(["--token", "override"])
    assert ns2.token == "override"
    print(f"token={ns.token} region={ns.region} override={ns2.token}")
    print("PASS")


if __name__ == "__main__":
    main()
