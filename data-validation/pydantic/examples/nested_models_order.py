"""嵌套模型：把多层 JSON 一次解析为强类型对象，并定位深层错误。"""

from pydantic import BaseModel, ValidationError


class Address(BaseModel):
    city: str
    zip_code: str


class Item(BaseModel):
    sku: str
    qty: int
    unit_price: float


class Order(BaseModel):
    order_id: int
    customer: str
    address: Address
    items: list[Item]
    meta: dict[str, int] = {}

    def total(self) -> float:
        return sum(i.qty * i.unit_price for i in self.items)


PAYLOAD = """
{
  "order_id": 1001,
  "customer": "Grace",
  "address": {"city": "Shanghai", "zip_code": "200000"},
  "items": [
    {"sku": "A1", "qty": 2, "unit_price": 9.5},
    {"sku": "B2", "qty": "3", "unit_price": 20}
  ],
  "meta": {"priority": 1}
}
"""


def main() -> None:
    order = Order.model_validate_json(PAYLOAD)
    print("城市      :", order.address.city)
    print("第二项    :", order.items[1])  # qty "3" -> 3
    print("订单总额  :", order.total())

    broken = {
        "order_id": 1,
        "customer": "X",
        "address": {"city": "SZ"},  # 缺 zip_code
        "items": [{"sku": "A", "qty": "many", "unit_price": 1}],
    }
    try:
        Order.model_validate(broken)
    except ValidationError as exc:
        for err in exc.errors():
            # loc 是完整路径，可直接定位到深层字段
            print("错误路径  :", ".".join(str(p) for p in err["loc"]), "->", err["msg"])


if __name__ == "__main__":
    main()
