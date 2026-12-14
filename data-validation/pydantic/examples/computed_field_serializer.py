"""computed_field / field_serializer / alias_generator：控制输出形态。"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, computed_field, field_serializer
from pydantic.alias_generators import to_camel


class Invoice(BaseModel):
    # 输入输出都可使用 camelCase 别名，Python 内部仍是 snake_case
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)

    unit_price: Decimal
    quantity: int
    tax_rate: Decimal = Decimal("0.06")

    @computed_field  # 出现在 model_dump / JSON schema(serialization) 中
    @property
    def total(self) -> Decimal:
        return (self.unit_price * self.quantity * (1 + self.tax_rate)).quantize(Decimal("0.01"))

    # Decimal 默认序列化成字符串，这里改成保留两位的 float 文本
    @field_serializer("unit_price", "tax_rate", "total", when_used="json")
    def ser_decimal(self, v: Decimal) -> str:
        return f"{v:.2f}"


def main() -> None:
    inv = Invoice.model_validate({"unitPrice": "19.90", "quantity": 3})
    print("python :", inv.model_dump())
    print("json   :", inv.model_dump_json(by_alias=True))
    print("通过字段名也能构造:", Invoice(unit_price=Decimal("1"), quantity=2).total)


if __name__ == "__main__":
    main()
