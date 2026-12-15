#!/usr/bin/env python3
def main():
    try:
        import prefect
        print("prefect=", prefect.__version__)
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
