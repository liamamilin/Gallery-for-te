"""显式选用 Draft202012Validator：编译一次 Schema，多次 is_valid / validate。"""

from jsonschema import Draft202012Validator

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "id": {"type": "string", "minLength": 1},
        "score": {"type": "number", "minimum": 0, "maximum": 100},
    },
    "required": ["id", "score"],
}


def main() -> None:
    validator = Draft202012Validator(SCHEMA)
    print("Validator 类:", type(validator).__name__)

    print("== is_valid ==")
    good = {"id": "u-1", "score": 88.5}
    bad = {"id": "u-2", "score": 120}
    print("合法:", validator.is_valid(good), "非法:", validator.is_valid(bad))
    assert validator.is_valid(good) is True
    assert validator.is_valid(bad) is False

    print("== validate 抛错 ==")
    try:
        validator.validate(bad)
    except Exception as exc:
        print("异常类型:", type(exc).__name__, "|", exc.message)
        assert type(exc).__name__ == "ValidationError"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("== 同一 Validator 复用 ==")
    results = [validator.is_valid({"id": f"u-{i}", "score": i * 10}) for i in range(3)]
    print("批量结果:", results)
    assert results == [True, True, True]

    print("PASS")


if __name__ == "__main__":
    main()
