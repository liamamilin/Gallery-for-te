"""Django migrations：CreateModel 操作草图（不写完整项目目录）。"""
from __future__ import annotations

import django
from django.conf import settings
from django.db import migrations, models


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        INSTALLED_APPS=["django.contrib.contenttypes"],
    )
    django.setup()


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Tag",
            fields=[
                ("id", models.AutoField(primary_key=True)),
                ("name", models.CharField(max_length=32)),
            ],
        )
    ]


def main() -> None:
    configure()
    op = Migration.operations[0]
    names = [f.name for f in op.fields]
    print("ops", type(op).__name__, "fields=", names)
    assert names == ["id", "name"]
    print("PASS")


if __name__ == "__main__":
    main()
