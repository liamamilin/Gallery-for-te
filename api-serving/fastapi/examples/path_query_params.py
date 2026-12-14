"""路径参数与查询参数：/items/{item_id}?q=&limit=。"""

from fastapi import FastAPI, Query
from fastapi.testclient import TestClient

app = FastAPI(title="path-query-params")


@app.get("/items/{item_id}")
def read_item(
    item_id: int,
    q: str | None = Query(default=None, max_length=32),
    limit: int = Query(default=10, ge=1, le=100),
) -> dict:
    return {"item_id": item_id, "q": q, "limit": limit}


def main() -> None:
    client = TestClient(app)
    ok = client.get("/items/42", params={"q": "notebook", "limit": 3})
    bad = client.get("/items/7", params={"limit": 0})
    print("合法请求:", ok.status_code, ok.json())
    print("limit=0 :", bad.status_code, bad.json()["detail"][0]["type"])


if __name__ == "__main__":
    main()
