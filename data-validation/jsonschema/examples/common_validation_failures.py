"""常见失败形态速览：required / type / enum / additionalProperties / minimum。"""

from jsonschema import Draft202012Validator

SCHEMA = {
    "type": "object",
    "properties": {
        "role": {"type": "string", "enum": ["admin", "user", "guest"]},
        "level": {"type": "integer", "minimum": 1},
        "active": {"type": "boolean"},
    },
    "required": ["role", "level", "active"],
    "additionalProperties": False,
}


def first_error(instance: dict) -> tuple[str, str]:
    validator = Draft202012Validator(SCHEMA)
    err = next(validator.iter_errors(instance))
    return err.validator, err.message


def main() -> None:
    cases = [
        ("required", {"level": 1, "active": True}),
        ("type", {"role": "admin", "level": "高", "active": True}),
        ("enum", {"role": "root", "level": 1, "active": True}),
        ("minimum", {"role": "user", "level": 0, "active": True}),
        ("additionalProperties", {"role": "user", "level": 1, "active": True, "hack": 1}),
    ]

    print("== 五种常见失败 ==")
    seen = []
    for expect, payload in cases:
        validator_name, message = first_error(payload)
        print(f"  {expect:22} -> {validator_name}: {message}")
        assert validator_name == expect, f"期望 {expect}，得到 {validator_name}"
        seen.append(validator_name)

    assert seen == ["required", "type", "enum", "minimum", "additionalProperties"]
    print("PASS")


if __name__ == "__main__":
    main()
