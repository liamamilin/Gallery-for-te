"""重试模式：对瞬时 503 / 网络错误做有限次退避重试（应用层包装）。"""

import time

import httpx

ATTEMPTS = {"n": 0}


def handler(request: httpx.Request) -> httpx.Response:
    ATTEMPTS["n"] += 1
    if ATTEMPTS["n"] < 3:
        return httpx.Response(503, json={"error": "busy", "n": ATTEMPTS["n"]})
    return httpx.Response(200, json={"ok": True, "n": ATTEMPTS["n"]})


def get_with_retries(client: httpx.Client, url: str, retries: int = 5) -> httpx.Response:
    last: Exception | httpx.Response | None = None
    for i in range(retries):
        r = client.get(url)
        if r.status_code < 500:
            return r
        last = r
        sleep = 0.01 * (2**i)
        print(f"retry#{i + 1} status={r.status_code} sleep={sleep:.3f}s")
        time.sleep(sleep)
    assert isinstance(last, httpx.Response)
    return last


def main() -> None:
    ATTEMPTS["n"] = 0
    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport, base_url="https://example.invalid") as client:
        r = get_with_retries(client, "/resource")
    print("final status:", r.status_code, r.json())
    print("server saw attempts:", ATTEMPTS["n"])


if __name__ == "__main__":
    main()
