"""基础校验：用 validate() 判断字典是否符合 Schema；失败抛 ValidationError。"""

from jsonschema import ValidationError, validate

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "age": {"type": "integer", "minimum": 0},
    },
    "required": ["name", "age"],
    "additionalProperties": False,
}


def main() -> None:
    print("== 合法实例 ==")
    ok = {"name": "张三", "age": 30}
    validate(instance=ok, schema=SCHEMA)
    print("通过:", ok)

    print("== 缺少必填字段 ==")
    try:
        validate(instance={"name": "李四"}, schema=SCHEMA)
    except ValidationError as exc:
        print("捕获 ValidationError:", exc.message)
        assert "age" in exc.message or exc.validator == "required"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("== 类型错误 ==")
    try:
        validate(instance={"name": "王五", "age": "三十"}, schema=SCHEMA)
    except ValidationError as exc:
        print("捕获 ValidationError:", exc.message)
        assert exc.validator == "type"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("PASS")


if __name__ == "__main__":
    main()
