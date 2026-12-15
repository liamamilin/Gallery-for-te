"""Django 函数视图：直接调用 HttpRequest → JsonResponse。"""
from __future__ import annotations

import json

import django
from django.conf import settings
from django.http import HttpRequest, JsonResponse


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        ROOT_URLCONF=__name__,
        ALLOWED_HOSTS=["*"],
    )
    django.setup()


def hello(request: HttpRequest) -> JsonResponse:
    name = request.GET.get("name", "guest")
    return JsonResponse({"ok": True, "name": name})


def main() -> None:
    configure()
    req = HttpRequest()
    req.method = "GET"
    req.META["SERVER_NAME"] = "testserver"
    req.META["SERVER_PORT"] = "80"
    resp = hello(req)
    body = json.loads(resp.content.decode())
    print(json.dumps(body, ensure_ascii=False))
    assert body == {"ok": True, "name": "guest"}
    assert resp.status_code == 200
    print("PASS")


if __name__ == "__main__":
    main()
