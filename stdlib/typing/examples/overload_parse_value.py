"""@overload：为 parse 声明两种调用形态，运行走同一实现。"""
from typing import overload


@overload
def parse(flag: str, as_bool: bool) -> bool: ...
@overload
def parse(flag: str, as_bool: bool) -> int: ...


def parse(flag: str, as_bool: bool = True):
    if as_bool:
        return flag.lower() in {"1", "true", "yes"}
    return int(flag)


def main() -> None:
    print(parse("true", True), parse("42", False))
    assert parse("yes", True) is True
    assert parse("7", False) == 7
    print("PASS")


if __name__ == "__main__":
    main()
