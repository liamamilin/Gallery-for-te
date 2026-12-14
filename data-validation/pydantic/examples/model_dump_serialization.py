"""序列化：model_dump / model_dump_json 的常用开关。"""

from datetime import datetime, timezone

from pydantic import BaseModel, Field


class Account(BaseModel):
    user_id: int = Field(alias="userId")
    name: str
    password_hash: str = Field(exclude=True)  # 永远不输出
    nickname: str | None = None
    created_at: datetime
    scores: dict[str, float] = {}


def main() -> None:
    acc = Account.model_validate(
        {
            "userId": 1,
            "name": "Ada",
            "password_hash": "x" * 8,
            "created_at": datetime(2026, 1, 2, 3, 4, tzinfo=timezone.utc),
            "scores": {"math": 99.5},
        }
    )

    print("python 模式 :", acc.model_dump())
    print("json 模式   :", acc.model_dump(mode="json"))  # datetime -> str
    print("按别名      :", acc.model_dump(by_alias=True, exclude_none=True))
    print("只含部分字段:", acc.model_dump(include={"name", "scores"}))
    print("JSON 字符串 :", acc.model_dump_json(by_alias=True, indent=None))

    # 只输出显式设置过的字段（PATCH 场景）
    patch = Account.model_construct(name="NewName")
    print("exclude_unset:", patch.model_dump(exclude_unset=True))


if __name__ == "__main__":
    main()
