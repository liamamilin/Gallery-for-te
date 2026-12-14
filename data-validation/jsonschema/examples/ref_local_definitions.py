"""本地 $ref：用 $defs 定义 Address，在 Person 中引用，避免重复写结构。"""

from jsonschema import Draft202012Validator, ValidationError

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$defs": {
        "address": {
            "type": "object",
            "properties": {
                "city": {"type": "string", "minLength": 1},
                "zip": {"type": "string", "pattern": "^[0-9]{5,6}$"},
            },
            "required": ["city", "zip"],
            "additionalProperties": False,
        }
    },
    "type": "object",
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "home": {"$ref": "#/$defs/address"},
        "office": {"$ref": "#/$defs/address"},
    },
    "required": ["name", "home"],
}


def main() -> None:
    validator = Draft202012Validator(SCHEMA)

    print("== 合法 Person ==")
    good = {
        "name": "张三",
        "home": {"city": "上海", "zip": "200000"},
        "office": {"city": "北京", "zip": "100000"},
    }
    validator.validate(good)
    print("通过:", good["name"], good["home"]["city"])

    print("== home.zip 不符合 pattern ==")
    bad = {
        "name": "李四",
        "home": {"city": "广州", "zip": "ABC"},
    }
    try:
        validator.validate(bad)
    except ValidationError as exc:
        path = list(exc.absolute_path)
        print("路径:", path, "|", exc.message)
        assert path == ["home", "zip"]
        assert exc.validator == "pattern"
    else:
        raise AssertionError("应抛出 ValidationError")

    print("PASS")


if __name__ == "__main__":
    main()
