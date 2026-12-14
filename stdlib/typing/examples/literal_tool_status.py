"""Literal：限制工具状态枚举值。"""
from typing import Literal


Status = Literal["pending", "running", "done", "error"]


def set_status(s: Status) -> Status:
    allowed = {"pending", "running", "done", "error"}
    if s not in allowed:
        raise ValueError(s)
    return s


def main() -> None:
    print(set_status("done"))
    try:
        set_status("weird")  # type: ignore[arg-type]
    except ValueError as e:
        print("拒绝:", e)
    print("PASS")


if __name__ == "__main__":
    main()
