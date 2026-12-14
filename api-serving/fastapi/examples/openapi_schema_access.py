"""读取自动生成的 OpenAPI schema（/openapi.json）。"""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

app = FastAPI(
    title="OpenAPI Demo",
    version="0.1.0",
    description="演示 schema 访问",
)


class Echo(BaseModel):
    text: str


@app.post("/echo", tags=["demo"], summary="回显文本")
def echo(body: Echo) -> Echo:
    return body


def main() -> None:
    client = TestClient(app)
    schema = client.get("/openapi.json").json()
    paths = sorted(schema["paths"])
    echo_post = schema["paths"]["/echo"]["post"]
    print("openapi:", schema["openapi"][:3] + "...")
    print("title  :", schema["info"]["title"], schema["info"]["version"])
    print("paths  :", paths)
    print("summary:", echo_post["summary"])
    print("tag    :", echo_post["tags"])
    # 也可在进程内直接取
    print("app.openapi paths:", sorted(app.openapi()["paths"]))


if __name__ == "__main__":
    main()
