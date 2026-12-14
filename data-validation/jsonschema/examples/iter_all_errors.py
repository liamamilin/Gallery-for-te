"""iter_errors：一次扫出实例上的全部校验错误，而不是停在第一个。"""

from jsonschema import Draft202012Validator

SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "age": {"type": "integer", "minimum": 0},
        "email": {"type": "string", "minLength": 3},
    },
    "required": ["name", "age", "email"],
    "additionalProperties": False,
}


def main() -> None:
    validator = Draft202012Validator(SCHEMA)
    bad = {
        "name": "",
        "age": -1,
        "email": "x",
        "extra": True,
    }

    errors = sorted(validator.iter_errors(bad), key=lambda e: list(e.absolute_path))
    print(f"共 {len(errors)} 个错误：")
    summaries = []
    for err in errors:
        path = ".".join(str(p) for p in err.absolute_path) or "(root)"
        line = f"  [{path}] {err.validator}: {err.message}"
        print(line)
        summaries.append((path, err.validator))

    assert len(errors) >= 3
    validators_seen = {e.validator for e in errors}
    assert "minLength" in validators_seen or "minimum" in validators_seen
    assert "additionalProperties" in validators_seen or any(
        e.validator == "additionalProperties" for e in errors
    )
    print("涉及关键字:", sorted(validators_seen))
    print("PASS")


if __name__ == "__main__":
    main()
