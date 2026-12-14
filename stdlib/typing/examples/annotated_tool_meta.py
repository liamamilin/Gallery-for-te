"""Annotated：给字段挂载 max_len 等元数据并运行时读取。"""
from typing import Annotated, get_args, get_origin, get_type_hints


MaxLen = 32
Query = Annotated[str, MaxLen]


class Tool:
    q: Query


def main() -> None:
    hints = get_type_hints(Tool, include_extras=True)
    ann = hints["q"]
    print("origin", get_origin(ann), "args", get_args(ann))
    assert get_origin(ann) is Annotated
    assert get_args(ann)[1] == 32
    print("PASS")


if __name__ == "__main__":
    main()
