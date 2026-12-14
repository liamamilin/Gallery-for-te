"""把 ValidationError 转成对前端/API 友好的错误结构。"""

import json

from pydantic import BaseModel, Field, ValidationError


class Profile(BaseModel):
    username: str = Field(min_length=3)
    age: int = Field(ge=0, le=150)
    emails: list[str]


# 业务侧自定义的中文消息（按 error type 映射）
MESSAGES = {
    "missing": "该字段必填",
    "string_too_short": "长度太短",
    "int_parsing": "必须是整数",
    "less_than_equal": "数值过大",
    "list_type": "必须是列表",
}


def to_api_errors(exc: ValidationError) -> list[dict]:
    return [
        {
            "field": ".".join(str(p) for p in e["loc"]),
            "code": e["type"],
            "message": MESSAGES.get(e["type"], e["msg"]),
            "input": e.get("input"),
        }
        for e in exc.errors()
    ]


def main() -> None:
    try:
        Profile.model_validate({"username": "ab", "age": "abc", "emails": "a@b.com"})
    except ValidationError as exc:
        print("错误数      :", exc.error_count())
        print("API 错误体  :")
        print(json.dumps(to_api_errors(exc), ensure_ascii=False, indent=2))
        # 也可以直接得到 JSON 字符串（url 字段在 include_url=False 时省略）
        print("原生 JSON   :", exc.json(include_url=False)[:80], "...")

    try:
        Profile.model_validate({"username": "alice", "age": 200, "emails": []})
    except ValidationError as exc:
        print("单条        :", to_api_errors(exc)[0]["message"])

    # model_validate_json 对非法 JSON 也抛 ValidationError (type=json_invalid)
    try:
        Profile.model_validate_json("{bad json")
    except ValidationError as exc:
        print("非法 JSON   :", exc.errors()[0]["type"])


if __name__ == "__main__":
    main()
