"""Django Admin：ModelAdmin 注册草图（不启 admin UI）。"""
from __future__ import annotations

import django
from django.conf import settings
from django.contrib import admin
from django.db import models


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        INSTALLED_APPS=[
            "django.contrib.contenttypes",
            "django.contrib.auth",
            "django.contrib.admin",
            "django.contrib.sessions",
            "django.contrib.messages",
        ],
        MIDDLEWARE=[],
        ROOT_URLCONF=__name__,
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        TEMPLATES=[{
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
            "OPTIONS": {"context_processors": []},
        }],
    )
    django.setup()


class Note(models.Model):
    title = models.CharField(max_length=80)

    class Meta:
        app_label = "gallery_admin"


class NoteAdmin(admin.ModelAdmin):
    list_display = ("id", "title")


urlpatterns = []


def main() -> None:
    configure()
    admin.site.register(Note, NoteAdmin)
    ma = admin.site._registry[Note]
    print(f"registered Note list_display={ma.list_display}")
    assert ma.list_display == ("id", "title")
    print("PASS")


if __name__ == "__main__":
    main()
