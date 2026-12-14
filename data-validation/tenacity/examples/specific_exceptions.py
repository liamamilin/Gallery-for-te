"""只对特定异常重试：网络类异常重试，业务错误（ValueError）立即抛出。"""

from tenacity import (
    retry,
    retry_if_exception_type,
    retry_if_not_exception_type,
    stop_after_attempt,
)

calls = {"n": 0}


@retry(
    retry=retry_if_exception_type((ConnectionError, TimeoutError)),
    stop=stop_after_attempt(4),
    wait=lambda retry_state: 0,  # 不等待，示例更快
    reraise=True,
)
def fetch(kind: str) -> str:
    calls["n"] += 1
    if kind == "network" and calls["n"] < 3:
        raise ConnectionError("连接被重置")
    if kind == "bad_input":
        raise ValueError("参数非法，重试没有意义")
    return "data"


class ClientError(Exception):
    """4xx 类客户端错误，不应重试。"""


@retry(
    retry=retry_if_not_exception_type(ClientError),
    stop=stop_after_attempt(3),
    wait=lambda retry_state: 0,
    reraise=True,
)
def other_errors_retry(kind: str) -> str:
    calls["n"] += 1
    if kind == "client":
        raise ClientError("400")
    if calls["n"] < 3:
        raise RuntimeError("服务端临时错误")
    return "recovered"


def main() -> None:
    calls["n"] = 0
    print("网络错误:", fetch("network"), "调用次数", calls["n"])
    assert calls["n"] == 3

    calls["n"] = 0
    try:
        fetch("bad_input")
    except ValueError as exc:
        print("ValueError 立即抛出:", exc, "调用次数", calls["n"])
        assert calls["n"] == 1

    calls["n"] = 0
    try:
        other_errors_retry("client")
    except ClientError:
        print("ClientError 不重试，调用次数", calls["n"])
        assert calls["n"] == 1

    calls["n"] = 0
    print("非 ClientError 都重试:", other_errors_retry("server"), "调用次数", calls["n"])
    assert calls["n"] == 3
    print("PASS")


if __name__ == "__main__":
    main()
