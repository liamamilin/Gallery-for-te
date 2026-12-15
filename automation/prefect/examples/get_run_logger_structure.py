#!/usr/bin/env python3
"""get_run_logger：在 harness 内的 flow 上下文打日志。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_prefect

require_prefect()
from prefect import flow, get_run_logger
from prefect.testing.utilities import prefect_test_harness


def main() -> int:
    with prefect_test_harness():

        @flow(name="log-flow")
        def demo():
            logger = get_run_logger()
            logger.info("hello-gallery")
            return type(logger).__name__

        name = demo()
        print("logger_type=", name)
        assert name
        print("OK: get_run_logger")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
