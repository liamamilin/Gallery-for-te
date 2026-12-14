"""TypeAdapter：不定义 BaseModel，直接校验 list / dict / TypedDict / dataclass。"""

from dataclasses import dataclass
from typing import TypedDict

from pydantic import TypeAdapter, ValidationError


class Point(TypedDict):
    x: int
    y: int


@dataclass
class Rect:
    w: float
    h: float


def main() -> None:
    ints = TypeAdapter(list[int])
    print("list[int]      :", ints.validate_python(["1", 2, 3.0]))
    print("from json      :", ints.validate_json("[4, 5, 6]"))

    scores = TypeAdapter(dict[str, float])
    print("dict[str,float]:", scores.validate_python({"a": "1.5", "b": 2}))

    pts = TypeAdapter(list[Point])
    print("TypedDict      :", pts.validate_python([{"x": 1, "y": "2"}]))

    rect = TypeAdapter(Rect).validate_python({"w": "3", "h": 4})
    print("dataclass      :", rect)

    # 序列化与 schema 同样可用
    print("dump_json      :", ints.dump_json([1, 2]).decode())
    print("json_schema    :", ints.json_schema())

    try:
        ints.validate_python(["x"])
    except ValidationError as exc:
        print("错误 loc       :", exc.errors()[0]["loc"])


if __name__ == "__main__":
    main()
