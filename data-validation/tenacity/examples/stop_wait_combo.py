"""stop / wait / retry 组合：| 与 + 运算符。

- stop_after_attempt(5) | stop_after_delay(0.3)：任一满足即停
- wait_fixed(0.01) + wait_random(0, 0.01)：固定 + 抖动
- retry_if_exception_type(IOError) | retry_if_result(is_none)：异常或返回 None 都重试
"""

import random
import time

from tenacity import (
    RetryError,
    Retrying,
    retry,
    retry_if_exception_type,
    retry_if_result,
    stop_after_attempt,
    stop_after_delay,
    wait_fixed,
    wait_random,
)

random.seed(0)
state = {"n": 0}


def is_none(value) -> bool:
    return value is None


@retry(
    stop=stop_after_attempt(5) | stop_after_delay(0.3),
    wait=wait_fixed(0.01) + wait_random(0, 0.01),
    retry=retry_if_exception_type(IOError) | retry_if_result(is_none),
)
def mixed_failures() -> str:
    state["n"] += 1
    n = state["n"]
    print(f"  第 {n} 次调用")
    if n == 1:
        raise IOError("磁盘繁忙")
    if n == 2:
        return None  # 触发 retry_if_result
    return "第 3 次得到有效结果"


def main() -> None:
    print("== 异常 + None 混合 ==")
    print(mixed_failures())
    assert state["n"] == 3

    print("== stop_after_delay 先于次数触发 ==")
    t0 = time.monotonic()
    slow_calls = {"n": 0}
    retryer = Retrying(
        stop=stop_after_attempt(100) | stop_after_delay(0.1),
        wait=wait_fixed(0.03),
    )

    def always_fail():
        slow_calls["n"] += 1
        raise IOError("always")

    try:
        retryer(always_fail)
    except RetryError:
        elapsed = time.monotonic() - t0
        print(f"因 stop_after_delay 放弃：远少于 100 次（实际 {slow_calls['n']} 次，随机时序略有差异），耗时 < 1s")
        assert slow_calls["n"] < 100 and 0.1 <= elapsed < 1.0
    print("PASS")


if __name__ == "__main__":
    main()
