#!/usr/bin/env python3
def main():
    from celery import Celery, group, chain, signature
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task
    def add(x, y):
        return x + y
    s = add.s(1, 2)
    g = group(add.s(1, 1), add.s(2, 2))
    c = chain(add.s(1, 2), add.s(3))
    print("sig=", type(s).__name__, "group=", type(g).__name__, "chain=", type(c).__name__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
