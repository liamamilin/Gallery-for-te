"""Django Template：字符串模板 + Context。"""
from __future__ import annotations

import django
from django.conf import settings
from django.template import Context, Template


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        TEMPLATES=[{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": False, "OPTIONS": {}}],
    )
    django.setup()


def main() -> None:
    configure()
    tpl = Template("Hello, {{ name }}")
    out = tpl.render(Context({"name": "Gallery"}))
    print(out)
    assert out == "Hello, Gallery"
    print("PASS")


if __name__ == "__main__":
    main()
