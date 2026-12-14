"""按返回值重试：对"结果不合格"而非"抛异常"的场景重试。

两种写法：
1. retry_if_result(predicate)：结果满足谓词就重试
2. 函数内 raise TryAgain：主动要求重试
并演示耗尽后用 retry_error_callback 返回最后一次结果。
"""

from tenacity import (
    TryAgain,
    retry,
    retry_if_result,
    stop_after_attempt,
)

queue = [None, "", "  ", "READY"]
idx = {"i": 0}


def is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


@retry(
    retry=retry_if_result(is_blank),
    stop=stop_after_attempt(6),
    wait=lambda retry_state: 0,
)
def poll_status() -> str | None:
    value = queue[min(idx["i"], len(queue) - 1)]
    idx["i"] += 1
    print(f"  轮询 #{idx['i']} -> {value!r}")
    return value


tries = {"n": 0}


@retry(stop=stop_after_attempt(5), wait=lambda retry_state: 0)
def raise_try_again() -> int:
    tries["n"] += 1
    if tries["n"] < 3:
        raise TryAgain  # 不是错误，只是"再来一次"
    return tries["n"]


def last_value(retry_state):
    """重试耗尽后返回最后一次的结果，而不是抛 RetryError。"""
    return retry_state.outcome.result()


@retry(
    retry=retry_if_result(lambda v: v is False),
    stop=stop_after_attempt(3),
    retry_error_callback=last_value,
    wait=lambda retry_state: 0,
)
def never_true() -> bool:
    return False


def main() -> None:
    print("== retry_if_result ==")
    value = poll_status()
    print("最终值:", value)
    assert value == "READY" and idx["i"] == 4

    print("== TryAgain ==")
    print("结果:", raise_try_again(), "调用次数", tries["n"])
    assert tries["n"] == 3

    print("== retry_error_callback ==")
    print("耗尽后返回:", never_true())
    assert never_true() is False
    print("PASS")


if __name__ == "__main__":
    main()
