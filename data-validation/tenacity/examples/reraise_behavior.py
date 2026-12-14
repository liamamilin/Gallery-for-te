"""reraise 行为对比：默认 RetryError / reraise=True / retry_error_callback 兜底。"""

from tenacity import RetryError, retry, stop_after_attempt


class UpstreamError(Exception):
    pass


def zero(retry_state):
    return 0


@retry(stop=stop_after_attempt(3), wait=zero)
def default_mode():
    raise UpstreamError("上游挂了")


@retry(stop=stop_after_attempt(3), wait=zero, reraise=True)
def reraise_mode():
    raise UpstreamError("上游挂了")


@retry(
    stop=stop_after_attempt(3),
    wait=zero,
    retry_error_callback=lambda rs: {"fallback": True, "last_error": str(rs.outcome.exception())},
)
def fallback_mode():
    raise UpstreamError("上游挂了")


def main() -> None:
    print("== 默认：包装为 RetryError ==")
    try:
        default_mode()
    except RetryError as exc:
        print("类型:", type(exc).__name__)
        print("是否 UpstreamError:", isinstance(exc, UpstreamError))
        print("原始异常:", repr(exc.last_attempt.exception()))
        print("尝试序号:", exc.last_attempt.attempt_number)
        assert not isinstance(exc, UpstreamError)

    print("== reraise=True：直接抛原始异常 ==")
    try:
        reraise_mode()
    except UpstreamError as exc:
        print("类型:", type(exc).__name__, "| 消息:", exc)
    except RetryError:
        raise AssertionError("不应是 RetryError")

    print("== retry_error_callback：返回兜底值，不抛异常 ==")
    out = fallback_mode()
    print("返回:", out)
    assert out == {"fallback": True, "last_error": "上游挂了"}
    print("PASS")


if __name__ == "__main__":
    main()
