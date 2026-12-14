"""MockTransport：不启服务，按请求路径返回预设响应做客户端单测。"""

import httpx


def handler(request: httpx.Request) -> httpx.Response:
    if request.url.path == "/users/1":
        return httpx.Response(200, json={"id": 1, "name": "Ada"})
    if request.method == "POST" and request.url.path == "/users":
        return httpx.Response(201, json={"id": 2, "created": True})
    return httpx.Response(404, json={"detail": "not found"})


def main() -> None:
    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport, base_url="https://api.example") as client:
        u = client.get("/users/1")
        c = client.post("/users", json={"name": "Linus"})
        missing = client.get("/nope")
    print("get user :", u.status_code, u.json())
    print("create   :", c.status_code, c.json())
    print("missing  :", missing.status_code, missing.json())


if __name__ == "__main__":
    main()
