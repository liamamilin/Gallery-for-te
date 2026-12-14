"""Pydantic 请求体：POST JSON 自动校验并返回创建结果。"""

from pydantic import BaseModel, Field
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI(title="pydantic-request-body")


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    price: float = Field(gt=0)
    tags: list[str] = []


class ItemOut(ItemIn):
    id: int


@app.post("/items", response_model=ItemOut, status_code=201)
def create_item(item: ItemIn) -> ItemOut:
    return ItemOut(id=1001, **item.model_dump())


def main() -> None:
    client = TestClient(app)
    ok = client.post("/items", json={"name": "mug", "price": 12.5, "tags": ["kitchen"]})
    bad = client.post("/items", json={"name": "x", "price": -1})
    print("创建成功:", ok.status_code, ok.json())
    print("价格非法:", bad.status_code, bad.json()["detail"][0]["loc"])


if __name__ == "__main__":
    main()
