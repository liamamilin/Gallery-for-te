"""自定义 format：注册 phone 断言，拒绝不符合 ^\\+?[0-9]{8,15}$ 的字符串。"""

import re

from jsonschema import Draft202012Validator, FormatChecker, ValidationError

PHONE_RE = re.compile(r"^\+?[0-9]{8,15}$")

checker = FormatChecker()


@checker.checks("phone", raises=ValueError)
def is_phone(value: object) -> bool:
    if not isinstance(value, str):
        return True  # 类型交给 type 关键字；format 只看字符串形态
    if not PHONE_RE.match(value):
        raise ValueError(f"不是合法 phone: {value!r}")
    return True


SCHEMA = {
    "type": "object",
    "properties": {
        "phone": {"type": "string", "format": "phone"},
    },
    "required": ["phone"],
}


def main() -> None:
    validator = Draft202012Validator(SCHEMA, format_checker=checker)

    print("== 合法 phone ==")
    good = {"phone": "+8613800138000"}
    validator.validate(good)
    print("通过:", good)

    print("== 非法 phone ==")
    try:
        validator.validate({"phone": "abc-123"})
    except ValidationError as exc:
        print("捕获:", exc.message)
        assert exc.validator == "format"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("== 位数过短 ==")
    try:
        validator.validate({"phone": "12345"})
    except ValidationError as exc:
        print("捕获:", exc.message)
    else:
        raise AssertionError("应抛出 ValidationError")

    print("PASS")


if __name__ == "__main__":
    main()
