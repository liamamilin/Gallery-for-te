"""泛型模型：一个 Page[T] / ApiResponse[T] 复用于不同数据类型。"""

from typing import Generic, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T")


class User(BaseModel):
    id: int
    name: str


class Product(BaseModel):
    sku: str
    price: float


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int = 1


class ApiResponse(BaseModel, Generic[T]):
    ok: bool
    data: T | None = None
    error: str | None = None


def main() -> None:
    raw = '{"ok": true, "data": {"items": [{"id": "1", "name": "Ada"}], "total": 1}}'

    resp = ApiResponse[Page[User]].model_validate_json(raw)
    print(resp)
    print("data.items[0] 类型:", type(resp.data.items[0]).__name__)

    # 同一泛型换一种类型参数
    resp2 = ApiResponse[Page[Product]].model_validate(
        {"ok": True, "data": {"items": [{"sku": "A", "price": "9.9"}], "total": 1}}
    )
    print(resp2.data.items[0])

    # 错误的内层类型会被精确定位
    try:
        ApiResponse[Page[User]].model_validate({"ok": True, "data": {"items": [{"id": "x"}], "total": 1}})
    except ValidationError as exc:
        print("错误 loc:", [e["loc"] for e in exc.errors()])


if __name__ == "__main__":
    main()
