"""从 ValidationError 读取 absolute_path / absolute_schema_path / validator_value。"""

from jsonschema import Draft202012Validator, ValidationError

SCHEMA = {
    "type": "object",
    "properties": {
        "user": {
            "type": "object",
            "properties": {
                "profile": {
                    "type": "object",
                    "properties": {
                        "age": {"type": "integer", "minimum": 0, "maximum": 150},
                    },
                    "required": ["age"],
                }
            },
            "required": ["profile"],
        }
    },
    "required": ["user"],
}


def main() -> None:
    validator = Draft202012Validator(SCHEMA)
    instance = {"user": {"profile": {"age": 200}}}

    print("== 嵌套字段越界 ==")
    try:
        validator.validate(instance)
    except ValidationError as exc:
        abs_path = list(exc.absolute_path)
        schema_path = list(exc.absolute_schema_path)
        print("message:", exc.message)
        print("absolute_path:", abs_path)
        print("absolute_schema_path:", schema_path)
        print("validator:", exc.validator)
        print("validator_value:", exc.validator_value)
        print("instance 片段:", exc.instance)
        assert abs_path == ["user", "profile", "age"]
        assert exc.validator == "maximum"
        assert exc.validator_value == 150
        assert exc.instance == 200
    else:
        raise AssertionError("应抛出 ValidationError")

    print("PASS")


if __name__ == "__main__":
    main()
