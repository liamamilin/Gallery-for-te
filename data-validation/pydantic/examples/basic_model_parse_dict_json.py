"""定义带校验的 BaseModel，并解析 dict / JSON 字符串。"""

from pydantic import BaseModel


class User(BaseModel):
    id: int
    name: str
    is_active: bool = True
    tags: list[str] = []


def main() -> None:
    # 1) 从 dict 解析：字符串 "42" 会按 lax 模式转成 int
    user = User.model_validate({"id": "42", "name": "Ada", "tags": ["admin"]})
    print("from dict :", user)
    print("id 类型   :", type(user.id).__name__, user.id)

    # 2) 直接从 JSON 字符串解析（比 json.loads + model_validate 更快）
    user2 = User.model_validate_json('{"id": 7, "name": "Linus", "is_active": false}')
    print("from json :", user2)

    # 3) 默认值生效，且可变默认值不会在实例间共享
    a, b = User(id=1, name="a"), User(id=2, name="b")
    a.tags.append("x")
    print("默认值隔离:", a.tags, b.tags)

    # 4) 校验失败抛 ValidationError
    try:
        User.model_validate({"id": "abc", "name": "Bad"})
    except Exception as exc:  # noqa: BLE001
        print("失败类型  :", type(exc).__name__)
        print(exc)


if __name__ == "__main__":
    main()
