"""Django URL：path / reverse / resolve。"""
from __future__ import annotations

import django
from django.conf import settings
from django.http import HttpResponse
from django.urls import path, resolve, reverse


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


def item_detail(request, pk: int):
    return HttpResponse(f"item-{pk}")


urlpatterns = [
    path("items/<int:pk>/", item_detail, name="item_detail"),
]


def main() -> None:
    configure()
    url = reverse("item_detail", kwargs={"pk": 7})
    print(url)
    match = resolve(url)
    print(match.url_name)
    assert url == "/items/7/"
    assert match.url_name == "item_detail"
    assert match.kwargs == {"pk": 7}
    print("PASS")


if __name__ == "__main__":
    main()
