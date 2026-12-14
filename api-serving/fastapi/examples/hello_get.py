"""最小 GET：返回 JSON 问候。"""

from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI(title="hello-get")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "hello, fastapi"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def main() -> None:
    client = TestClient(app)
    r1 = client.get("/")
    r2 = client.get("/health")
    print("GET /      :", r1.status_code, r1.json())
    print("GET /health:", r2.status_code, r2.json())


if __name__ == "__main__":
    main()
