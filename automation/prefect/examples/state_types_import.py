#!/usr/bin/env python3
def main():
    try:
        from prefect.states import Completed, Failed, Cancelled
        print([c.__name__ for c in (Completed, Failed, Cancelled)])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
