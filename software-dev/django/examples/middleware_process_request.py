"""Django 中间件：__call__ 包装 get_response。"""
from __future__ import annotations

import django
from django.conf import settings
from django.http import HttpRequest, HttpResponse


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        ALLOWED_HOSTS=["*"],
    )
    django.setup()


class GalleryHeaderMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request.gallery_seen = True
        response = self.get_response(request)
        response["X-Gallery"] = "1"
        return response


def main() -> None:
    configure()

    def get_response(request: HttpRequest) -> HttpResponse:
        assert getattr(request, "gallery_seen", False)
        return HttpResponse("ok")

    mw = GalleryHeaderMiddleware(get_response)
    req = HttpRequest()
    req.method = "GET"
    resp = mw(req)
    print(f"X-Gallery={resp['X-Gallery']}")
    assert resp["X-Gallery"] == "1"
    print("PASS")


if __name__ == "__main__":
    main()
