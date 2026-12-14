"""Future.result(timeout=...)：超时抛 TimeoutError。"""
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeout


def hang() -> str:
    time.sleep(1.0)
    return "late"


def main() -> None:
    with ThreadPoolExecutor(max_workers=1) as ex:
        fut = ex.submit(hang)
        try:
            fut.result(timeout=0.05)
            raise AssertionError("应超时")
        except FuturesTimeout:
            print("捕获 TimeoutError（预期）")
        # 不 cancel 也可持续等待；这里取消避免进程悬挂
        fut.cancel()
    print("PASS")


if __name__ == "__main__":
    main()
