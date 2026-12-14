"""get_args：解析 Union/Literal 允许的工具名集合。"""
from typing import Literal, Union, get_args, get_origin

ToolName = Literal["search", "calc", "retrieve"]


def main() -> None:
    assert get_origin(ToolName) is Literal
    names = set(get_args(ToolName))
    print("tools:", sorted(names))
    assert names == {"search", "calc", "retrieve"}
    u = Union[int, str]
    print("union args:", get_args(u))
    print("PASS")


if __name__ == "__main__":
    main()
