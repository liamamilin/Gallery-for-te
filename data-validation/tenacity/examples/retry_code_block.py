"""重试代码块：for attempt in Retrying(...) + with attempt，不必包成函数，可共享外层变量。"""

from tenacity import RetryError, Retrying, retry_if_exception_type, stop_after_attempt, wait_fixed


def main() -> None:
    log: list[str] = []
    value = None

    print("== 代码块第 3 次成功 ==")
    for attempt in Retrying(stop=stop_after_attempt(5), wait=wait_fixed(0)):
        with attempt:
            n = attempt.retry_state.attempt_number
            log.append(f"尝试{n}")
            print(f"  尝试 #{n}")
            if n < 3:
                raise ConnectionError("暂时不可用")
            value = f"成功于第 {n} 次"
    print("value =", value, "| log =", log)
    assert value == "成功于第 3 次"

    print("== 只对 OSError 重试，其他异常直接冒泡 ==")
    try:
        for attempt in Retrying(stop=stop_after_attempt(3), retry=retry_if_exception_type(OSError)):
            with attempt:
                raise KeyError("配置缺失")
    except KeyError as exc:
        print("KeyError 未被重试:", exc)

    print("== 用 Retrying 实例直接调用函数，参数运行时决定 ==")
    max_attempts = 2
    calls = {"n": 0}

    def never_good(x):
        calls["n"] += 1
        raise ValueError(f"bad {x}")

    retryer = Retrying(stop=stop_after_attempt(max_attempts), reraise=True)
    try:
        retryer(never_good, "demo")
    except ValueError as exc:
        print("reraise 后得到原始异常:", exc, "| 调用次数", calls["n"])
        assert calls["n"] == 2
    print("PASS")


if __name__ == "__main__":
    main()
