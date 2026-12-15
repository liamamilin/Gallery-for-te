#!/usr/bin/env python3
def main():
    from prefect import task
    @task(retries=2, retry_delay_seconds=1)
    def flaky():
        return 1
    print("retries=", getattr(flaky, "retries", None) or flaky.__prefect_task__.retries)
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
