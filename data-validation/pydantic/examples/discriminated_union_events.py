"""联合类型与 discriminated union：按 type 字段精确分派到对应模型。"""

from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter, ValidationError


class Click(BaseModel):
    type: Literal["click"]
    x: int
    y: int


class KeyPress(BaseModel):
    type: Literal["key"]
    key: str


class Scroll(BaseModel):
    type: Literal["scroll"]
    delta: float


# discriminator 让 pydantic 直接根据 type 选模型，报错也只针对命中的分支
Event = Annotated[Click | KeyPress | Scroll, Field(discriminator="type")]
events_adapter = TypeAdapter(list[Event])


def main() -> None:
    raw = [
        {"type": "click", "x": 10, "y": "20"},
        {"type": "key", "key": "Enter"},
        {"type": "scroll", "delta": -3.5},
    ]
    events = events_adapter.validate_python(raw)
    for e in events:
        print(type(e).__name__, e)

    # 普通 Union 会把所有分支的错误都报出来；discriminated 只报命中分支
    try:
        events_adapter.validate_python([{"type": "click", "x": 1}])
    except ValidationError as exc:
        print("缺字段 :", exc.errors()[0]["loc"], exc.errors()[0]["type"])

    try:
        events_adapter.validate_python([{"type": "drag"}])
    except ValidationError as exc:
        print("未知 type:", exc.errors()[0]["type"])


if __name__ == "__main__":
    main()
