#!/usr/bin/env python3
"""task_always_eager：进程内执行说明（≠ 真实 broker/worker 验证）。"""
from celery import Celery


def main() -> int:
    app = Celery("gallery_eager", broker="memory://", backend="cache+memory://")
    app.conf.task_always_eager = True
    app.conf.task_eager_propagates = True

    @app.task
    def add(x, y):
        return x + y

    result = add.delay(4, 5).get()
    print("eager=", app.conf.task_always_eager)
    print("result=", result)
    assert result == 9
    print("NOTE: eager ≠ 真实 worker/broker 验证")
    print("OK: eager mode note")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
