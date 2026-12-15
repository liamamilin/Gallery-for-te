#!/usr/bin/env python3
def main():
    import celery
    print("celery=", celery.__version__)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
