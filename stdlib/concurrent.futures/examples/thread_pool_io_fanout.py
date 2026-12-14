"""ThreadPoolExecutor：并发模拟多个阻塞 HTTP/SDK 调用。"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def blocking_call(i: int) -> dict:
    time.sleep(0.05)
    return {"id": i, "ok": True}


def main() -> None:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(blocking_call, i) for i in range(8)]
        results = [f.result() for f in as_completed(futs)]
    elapsed = time.perf_counter() - t0
    print("结果数:", len(results), f"耗时 {elapsed:.3f}s")
    assert len(results) == 8 and elapsed < 0.25
    print("PASS")


if __name__ == "__main__":
    main()
