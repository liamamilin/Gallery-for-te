"""内置 FormatChecker：校验 format=email；未传入 checker 时 format 默认不强制。"""

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

SCHEMA = {
    "type": "object",
    "properties": {
        "email": {"type": "string", "format": "email"},
    },
    "required": ["email"],
}


def main() -> None:
    bare = Draft202012Validator(SCHEMA)
    with_fmt = Draft202012Validator(SCHEMA, format_checker=FormatChecker())

    print("== 无 FormatChecker：畸形 email 也会通过 ==")
    weird = {"email": "not-an-email"}
    assert bare.is_valid(weird) is True
    print("bare.is_valid(not-an-email) =", bare.is_valid(weird))

    print("== 有 FormatChecker：拒绝畸形 email ==")
    try:
        with_fmt.validate(weird)
    except ValidationError as exc:
        print("捕获:", exc.message)
        assert exc.validator == "format"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("== 合法 email ==")
    good = {"email": "user@example.com"}
    with_fmt.validate(good)
    print("通过:", good)

    print("PASS")


if __name__ == "__main__":
    main()
