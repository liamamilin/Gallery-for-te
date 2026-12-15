#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    print("name=", add.name, "type=", type(add))
    assert callable(add.run)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
