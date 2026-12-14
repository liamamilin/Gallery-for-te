"""as_completed：打印完成进度（已完成/总数）。"""
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def work(i: int) -> int:
    time.sleep(0.02 * ((i % 3) + 1))
    return i * i


def main() -> None:
    n = 6
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(work, i): i for i in range(n)}
        done = 0
        for fut in as_completed(futs):
            done += 1
            print(f"进度 {done}/{n} -> {fut.result()}")
    assert done == n
    print("PASS")


if __name__ == "__main__":
    main()
