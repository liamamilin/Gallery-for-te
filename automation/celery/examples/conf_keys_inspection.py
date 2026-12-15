#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    keys = ["task_serializer", "accept_content", "result_backend", "broker_url", "timezone"]
    for k in keys:
        print(k, "=", app.conf.get(k))
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
