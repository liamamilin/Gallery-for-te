#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    @app.task(bind=True)
    def ping(self, msg):
        print("has_request=", hasattr(self, "request"), "msg=", msg)
        return msg
    assert ping.run("hi") == "hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
