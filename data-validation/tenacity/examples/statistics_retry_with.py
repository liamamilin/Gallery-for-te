"""运行时调整与统计：func.retry.statistics、retry_with 覆盖参数。"""

from tenacity import RetryError, retry, stop_after_attempt, wait_none


class Boom(Exception):
    pass


@retry(stop=stop_after_attempt(3), wait=wait_none())
def always_boom():
    raise Boom("x")


_state = {"n": 0}


@retry(stop=stop_after_attempt(5), wait=wait_none())
def succeeds_on_second():
    _state["n"] += 1
    if _state["n"] < 2:
        raise Boom("first")
    return "ok"


def main() -> None:
    print("== statistics（最近一次调用） ==")
    try:
        always_boom()
    except RetryError:
        pass
    stats = dict(always_boom.retry.statistics)
    print("attempt_number:", stats["attempt_number"])
    print("keys:", sorted(stats))
    assert stats["attempt_number"] == 3

    print("== 成功路径的 statistics ==")
    succeeds_on_second()
    print("attempt_number:", succeeds_on_second.retry.statistics["attempt_number"])
    assert succeeds_on_second.retry.statistics["attempt_number"] == 2

    print("== retry_with：得到一个改了 stop 的新包装函数 ==")
    # retry_with 返回新的包装函数，统计保存在新对象上，不影响原函数
    wrapped = always_boom.retry_with(stop=stop_after_attempt(4))
    try:
        wrapped()
    except RetryError:
        pass
    print("新包装函数 attempt_number:", wrapped.retry.statistics["attempt_number"])
    assert wrapped.retry.statistics["attempt_number"] == 4

    print("== 原函数策略不变 ==")
    try:
        always_boom()
    except RetryError:
        pass
    assert always_boom.retry.statistics["attempt_number"] == 3
    print("原函数仍为 3 次")
    print("PASS")


if __name__ == "__main__":
    main()
