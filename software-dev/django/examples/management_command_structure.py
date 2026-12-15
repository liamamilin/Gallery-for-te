"""Django management command：BaseCommand + call_command。"""
from __future__ import annotations

import io

import django
from django.conf import settings
from django.core.management.base import BaseCommand


def configure() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="gallery-formal-only-not-for-prod",
        INSTALLED_APPS=[],
    )
    django.setup()


class Command(BaseCommand):
    help = "Say hello"

    def add_arguments(self, parser):
        parser.add_argument("--name", default="world")

    def handle(self, *args, **options):
        self.stdout.write(f"greet: {options['name']}")


def main() -> None:
    configure()
    buf = io.StringIO()
    # 直接实例化执行，避免依赖 app management 发现路径
    cmd = Command(stdout=buf, stderr=buf)
    cmd.run_from_argv(["manage.py", "hello", "--name", "world"])
    out = buf.getvalue()
    print(out.strip())
    assert "greet: world" in out
    print("PASS")


if __name__ == "__main__":
    main()
