"""固定次数重试：最多 3 次，第 3 次成功；另演示超过次数后抛出 RetryError。"""

from tenacity import RetryError, retry, stop_after_attempt

calls = {"n": 0}


@retry(stop=stop_after_attempt(3))
def flaky_succeeds_on_third() -> str:
    calls["n"] += 1
    print(f"  调用 #{calls['n']}")
    if calls["n"] < 3:
        raise ConnectionError(f"第 {calls['n']} 次失败")
    return "ok"


@retry(stop=stop_after_attempt(3))
def always_fails() -> None:
    calls["n"] += 1
    print(f"  调用 #{calls['n']}")
    raise ConnectionError("一直失败")


def main() -> None:
    print("== 第 3 次成功 ==")
    result = flaky_succeeds_on_third()
    print("结果:", result, "总调用次数:", calls["n"])
    assert result == "ok" and calls["n"] == 3

    print("== 始终失败：3 次后放弃 ==")
    calls["n"] = 0
    try:
        always_fails()
    except RetryError as exc:
        inner = exc.last_attempt.exception()
        print("捕获 RetryError，最后一次异常:", repr(inner))
        print("总调用次数:", calls["n"])
        assert calls["n"] == 3 and isinstance(inner, ConnectionError)
    else:
        raise AssertionError("应抛出 RetryError")
    print("PASS")


if __name__ == "__main__":
    main()
