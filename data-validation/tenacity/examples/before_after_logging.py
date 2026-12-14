"""before / after / before_sleep 回调与日志。

同一个函数分别展示三种钩子触发时机，日志输出到 stdout（无时间戳，输出稳定）。
"""

import logging
import sys

from tenacity import (
    RetryCallState,
    after_log,
    before_log,
    before_sleep_log,
    retry,
    stop_after_attempt,
)

logging.basicConfig(stream=sys.stdout, level=logging.DEBUG, format="%(levelname)s | %(message)s")
logger = logging.getLogger("demo")


def make_flaky():
    state = {"n": 0}

    def flaky() -> str:
        state["n"] += 1
        if state["n"] < 3:
            raise ConnectionError(f"失败 #{state['n']}")
        return "ok"

    return flaky


def zero_wait(retry_state: RetryCallState) -> float:
    return 0


def main() -> None:
    print("== before_log：每次调用之前 ==")
    f = retry(stop=stop_after_attempt(3), wait=zero_wait, before=before_log(logger, logging.INFO))(make_flaky())
    f()

    print("== after_log：仅在『失败的』尝试之后触发，成功那次不触发 ==")
    f = retry(stop=stop_after_attempt(3), wait=zero_wait, after=after_log(logger, logging.INFO))(make_flaky())
    f()

    print("== before_sleep_log：只在即将重试、睡眠之前 ==")
    f = retry(
        stop=stop_after_attempt(3),
        wait=zero_wait,
        before_sleep=before_sleep_log(logger, logging.WARNING),
    )(make_flaky())
    f()

    print("== 自定义回调：读取 retry_state ==")

    def my_before_sleep(rs: RetryCallState) -> None:
        exc = rs.outcome.exception()
        print(f"CUSTOM | 第 {rs.attempt_number} 次失败: {exc!r}，已耗时 {rs.seconds_since_start:.0f}s，准备重试")

    f = retry(stop=stop_after_attempt(3), wait=zero_wait, before_sleep=my_before_sleep)(make_flaky())
    assert f() == "ok"
    print("PASS")


if __name__ == "__main__":
    main()
