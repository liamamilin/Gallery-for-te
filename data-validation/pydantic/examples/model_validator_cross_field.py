"""model_validator：做跨字段校验（日期区间、密码确认）。"""

from datetime import date

from pydantic import BaseModel, ValidationError, model_validator


class Booking(BaseModel):
    start: date
    end: date
    guests: int = 1

    @model_validator(mode="after")
    def check_range(self) -> "Booking":
        if self.end <= self.start:
            raise ValueError("end 必须晚于 start")
        return self

    @property
    def nights(self) -> int:
        return (self.end - self.start).days


class Register(BaseModel):
    password: str
    confirm: str

    # mode="before" 处理原始输入（此处允许前端传 password2 作为别名）
    @model_validator(mode="before")
    @classmethod
    def alias_confirm(cls, data):
        if isinstance(data, dict) and "password2" in data and "confirm" not in data:
            data = {**data, "confirm": data["password2"]}
        return data

    @model_validator(mode="after")
    def passwords_match(self) -> "Register":
        if self.password != self.confirm:
            raise ValueError("两次密码不一致")
        return self


def main() -> None:
    b = Booking(start="2026-01-01", end="2026-01-05")
    print("入住晚数:", b.nights)

    for payload in (
        {"start": "2026-02-10", "end": "2026-02-01"},
    ):
        try:
            Booking(**payload)
        except ValidationError as exc:
            print("Booking 失败:", exc.errors()[0]["msg"])

    print("Register OK:", Register.model_validate({"password": "s3cret", "password2": "s3cret"}).confirm)
    try:
        Register(password="a", confirm="b")
    except ValidationError as exc:
        print("Register 失败:", exc.errors()[0]["msg"])


if __name__ == "__main__":
    main()
