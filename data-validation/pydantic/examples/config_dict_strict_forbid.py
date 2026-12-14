"""ConfigDict：禁止多余字段、去空白、冻结、赋值时重新校验、严格模式。"""

from pydantic import BaseModel, ConfigDict, ValidationError


class Strict(BaseModel):
    model_config = ConfigDict(
        extra="forbid",  # 多余字段直接报错
        str_strip_whitespace=True,  # 字符串自动 strip
        validate_assignment=True,  # 赋值时重新校验
        strict=True,  # 禁用 "42" -> 42 之类的隐式转换
    )
    name: str
    age: int


class Frozen(BaseModel):
    model_config = ConfigDict(frozen=True)  # 不可变且可哈希
    x: int
    y: int


def main() -> None:
    s = Strict(name="  Ada  ", age=30)
    print("strip :", repr(s.name))

    for label, fn in [
        ("多余字段", lambda: Strict(name="a", age=1, extra_field=1)),
        ("strict 拒绝 '30'", lambda: Strict(name="a", age="30")),
    ]:
        try:
            fn()
        except ValidationError as exc:
            print(f"{label}: {exc.errors()[0]['type']}")

    try:
        s.age = "old"  # validate_assignment 生效
    except ValidationError as exc:
        print("赋值校验:", exc.errors()[0]["type"])

    p = Frozen(x=1, y=2)
    try:
        p.x = 5
    except ValidationError as exc:
        print("frozen :", exc.errors()[0]["type"])
    print("可哈希 :", hash(p) == hash(Frozen(x=1, y=2)))


if __name__ == "__main__":
    main()
