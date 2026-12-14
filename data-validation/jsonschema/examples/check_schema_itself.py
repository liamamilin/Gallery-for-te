"""check_schema：先确认 Schema 自身合法，再拿去校验实例。"""

from jsonschema import Draft202012Validator, SchemaError

GOOD_SCHEMA = {
    "type": "object",
    "properties": {
        "n": {"type": "integer", "minimum": 1},
    },
    "required": ["n"],
}

# type 写成非法值，Schema 本身不合格
BAD_SCHEMA = {
    "type": "object",
    "properties": {
        "n": {"type": "not-a-real-type"},
    },
}


def main() -> None:
    print("== 合法 Schema ==")
    Draft202012Validator.check_schema(GOOD_SCHEMA)
    print("check_schema 通过")
    Draft202012Validator(GOOD_SCHEMA).validate({"n": 3})
    print("实例校验通过: {'n': 3}")

    print("== 非法 Schema ==")
    try:
        Draft202012Validator.check_schema(BAD_SCHEMA)
    except SchemaError as exc:
        print("捕获 SchemaError:", exc.message)
        assert "not-a-real-type" in str(exc) or exc.validator in {"enum", "const", "anyOf", "type"}
    else:
        raise AssertionError("应抛出 SchemaError")

    print("PASS")


if __name__ == "__main__":
    main()
