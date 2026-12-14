"""lifespan：启动时初始化资源，关闭时清理，请求中可读取。"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = {"ready": True, "hits": 0}
    print("startup: db ready")
    yield
    app.state.db["ready"] = False
    print("shutdown: db closed, hits=", app.state.db["hits"])


app = FastAPI(title="lifespan-startup", lifespan=lifespan)


@app.get("/stats")
def stats(request: Request) -> dict:
    request.app.state.db["hits"] += 1
    return {"ready": request.app.state.db["ready"], "hits": request.app.state.db["hits"]}


def main() -> None:
    with TestClient(app) as client:
        r1 = client.get("/stats")
        r2 = client.get("/stats")
        print("第1次:", r1.json())
        print("第2次:", r2.json())
    # 退出 with 后 lifespan shutdown 已执行


if __name__ == "__main__":
    main()
