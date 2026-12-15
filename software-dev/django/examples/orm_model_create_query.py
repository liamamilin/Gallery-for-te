"""Django ORM：settings.configure + 内存 SQLite 创建/查询。"""
from __future__ import annotations

import django
from django.conf import settings
from django.db import connection, models


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        INSTALLED_APPS=["__main__"],
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        USE_TZ=True,
        TIME_ZONE="UTC",
        DEFAULT_AUTO_FIELD="django.db.models.AutoField",
    )
    django.setup()


class Book(models.Model):
    title = models.CharField(max_length=120)
    pages = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "__main__"

    def __str__(self) -> str:
        return f"Book(id={self.pk}, title={self.title!r})"


def main() -> None:
    configure()
    with connection.schema_editor() as editor:
        editor.create_model(Book)
    Book.objects.create(title="Django Gallery", pages=42)
    hit = Book.objects.get(title="Django Gallery")
    print(hit)
    assert hit.pages == 42
    print("PASS")


if __name__ == "__main__":
    main()
