#!/usr/bin/env python3
"""本地调用 flow：用 prefect_test_harness，不连 Cloud。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _gallery_runtime import require_prefect

require_prefect()
from prefect import flow, task
from prefect.testing.utilities import prefect_test_harness


def main() -> int:
    with prefect_test_harness():

        @task
        def add(x, y):
            return x + y

        @flow(name="gallery-add")
        def demo(a, b):
            return add(a, b)

        result = demo(2, 3)
        print("result=", result)
        assert result == 5
        print("OK: local flow via test harness")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
