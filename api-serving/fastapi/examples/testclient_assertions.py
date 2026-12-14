"""把 TestClient 断言写成可运行验收脚本（非 pytest 也可）。"""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

app = FastAPI(title="testclient-assertions")

STORE = {"count": 0}


@app.post("/bump")
def bump() -> dict[str, int]:
    STORE["count"] += 1
    return {"count": STORE["count"]}


@app.get("/bump/{n}")
def require_at_least(n: int) -> dict[str, int]:
    if STORE["count"] < n:
        raise HTTPException(status_code=409, detail="not enough bumps")
    return {"count": STORE["count"], "required": n}


def main() -> None:
    STORE["count"] = 0
    client = TestClient(app)

    assert client.post("/bump").json() == {"count": 1}
    assert client.post("/bump").status_code == 200
    early = client.get("/bump/5")
    assert early.status_code == 409
    # 再 bump 三次 → count=5，满足 /bump/5
    for _ in range(3):
        client.post("/bump")
    ok = client.get("/bump/5")
    assert ok.status_code == 200
    assert ok.json()["count"] == 5

    print("assertions: all passed")
    print("final     :", ok.json())


if __name__ == "__main__":
    main()
