"""Generic：Result[T] 盒子承载成功值或错误字符串。"""
from typing import Generic, TypeVar, Union

T = TypeVar("T")


class Result(Generic[T]):
    def __init__(self, value: T | None = None, error: str | None = None):
        self.value = value
        self.error = error

    def unwrap(self) -> T:
        if self.error is not None or self.value is None:
            raise RuntimeError(self.error or "empty")
        return self.value


def main() -> None:
    ok: Result[int] = Result(value=7)
    bad: Result[int] = Result(error="parse failed")
    print("ok", ok.unwrap())
    try:
        bad.unwrap()
    except RuntimeError as e:
        print("bad", e)
    print("PASS")


if __name__ == "__main__":
    main()
