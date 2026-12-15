#!/usr/bin/env python3
def main():
    from celery import Celery
    app = Celery("gallery", broker="memory://", backend="cache+memory://")
    print("main=", app.main)
    print("broker_url=", app.conf.broker_url)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
