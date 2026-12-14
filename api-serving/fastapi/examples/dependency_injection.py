"""Depends：抽取公共鉴权头，注入到多个路由。"""

from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.testclient import TestClient

app = FastAPI(title="dependency-injection")


def require_token(x_token: Annotated[str | None, Header()] = None) -> str:
    if x_token != "secret-token":
        raise HTTPException(status_code=401, detail="invalid token")
    return x_token


Token = Annotated[str, Depends(require_token)]


@app.get("/me")
def me(token: Token) -> dict[str, str]:
    return {"user": "ada", "token_prefix": token[:6]}


@app.get("/admin")
def admin(token: Token) -> dict[str, str]:
    return {"role": "admin", "ok": "true"}


def main() -> None:
    client = TestClient(app)
    denied = client.get("/me")
    ok = client.get("/me", headers={"X-Token": "secret-token"})
    admin_ok = client.get("/admin", headers={"X-Token": "secret-token"})
    print("无 token :", denied.status_code, denied.json())
    print("有 token :", ok.status_code, ok.json())
    print("admin   :", admin_ok.status_code, admin_ok.json())


if __name__ == "__main__":
    main()
