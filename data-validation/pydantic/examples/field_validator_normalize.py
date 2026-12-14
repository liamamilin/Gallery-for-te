"""field_validator：在字段级别清洗（before）与校验（after）数据。"""

from pydantic import BaseModel, ValidationError, field_validator


class Signup(BaseModel):
    email: str
    username: str
    tags: list[str]

    # mode="before"：拿到的是原始输入，可先做类型整理
    @field_validator("tags", mode="before")
    @classmethod
    def split_tags(cls, v):
        if isinstance(v, str):
            return [t.strip() for t in v.split(",") if t.strip()]
        return v

    # 默认 mode="after"：拿到的是已转换好的值
    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        v = v.strip().lower()
        if "@" not in v or v.startswith("@") or v.endswith("@"):
            raise ValueError("邮箱格式不正确")
        return v

    # 一个校验器可以同时作用于多个字段
    @field_validator("username", "email")
    @classmethod
    def no_spaces(cls, v: str) -> str:
        if " " in v:
            raise ValueError("不能包含空格")
        return v


def main() -> None:
    s = Signup(email="  Alice@Example.COM ", username="alice", tags="python, pydantic ,,web")
    print(s)

    try:
        Signup(email="not-an-email", username="bad name", tags=["x"])
    except ValidationError as exc:
        for err in exc.errors():
            print(f"{err['loc'][0]}: {err['msg']}")


if __name__ == "__main__":
    main()
