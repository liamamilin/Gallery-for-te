#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    print("run=", add.run(2, 3), "call=", add(2, 3))
    assert add.run(2, 3) == 5
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
