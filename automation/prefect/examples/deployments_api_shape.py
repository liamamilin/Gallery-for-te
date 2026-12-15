#!/usr/bin/env python3
"""deployments API 形状检查（不调用真实 deploy）。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_prefect

require_prefect()
from prefect import flow


def main() -> int:
    @flow(name="gallery-deploy-shape")
    def noop():
        return 1

    attrs = {
        "deploy": hasattr(noop, "deploy"),
        "to_deployment": hasattr(noop, "to_deployment"),
        "serve": hasattr(noop, "serve"),
    }
    print("attrs=", attrs)
    assert any(attrs.values())
    print("NOTE: 仅 API 形状，不启动 server/cloud")
    print("OK: deployments API shape")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
