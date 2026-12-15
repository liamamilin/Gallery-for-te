#!/usr/bin/env python3
"""Celery(..., include=[...]) 模块包含模式。"""
from celery import Celery


def main() -> int:
    modules = ["gallery_tasks.jobs", "gallery_tasks.reports"]
    app = Celery("gallery_include", include=modules)
    print("main=", app.main)
    print("include_arg=", modules)
    inc = getattr(app.conf, "include", None)
    print("conf_include=", list(inc) if inc else None)
    assert app.main == "gallery_include"
    print("OK: include modules pattern")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
