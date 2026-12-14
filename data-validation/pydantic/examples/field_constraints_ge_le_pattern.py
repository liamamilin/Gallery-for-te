"""用 Field 声明数值范围、字符串长度与正则约束。"""

from typing import Annotated

from pydantic import BaseModel, Field, ValidationError

# 可复用的约束类型别名
Percent = Annotated[float, Field(ge=0, le=100)]


class Product(BaseModel):
    sku: str = Field(pattern=r"^[A-Z]{3}-\d{4}$", description="如 ABC-1234")
    name: str = Field(min_length=2, max_length=20)
    price: float = Field(gt=0, description="单价，必须大于 0")
    stock: int = Field(default=0, ge=0, le=10_000)
    discount: Percent = 0
    tags: list[str] = Field(default_factory=list, max_length=3)


def main() -> None:
    ok = Product(sku="ABC-1234", name="键盘", price=199.0, stock=50, discount=15.5)
    print("合法:", ok)

    bad = {
        "sku": "abc-12",
        "name": "x",
        "price": 0,
        "stock": -1,
        "discount": 120,
        "tags": ["a", "b", "c", "d"],
    }
    try:
        Product(**bad)
    except ValidationError as exc:
        print(f"共 {exc.error_count()} 个错误:")
        for err in exc.errors():
            print(f"  {err['loc'][0]:<9} {err['type']:<18} {err['msg']}")


if __name__ == "__main__":
    main()
