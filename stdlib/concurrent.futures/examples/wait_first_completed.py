"""wait(FIRST_COMPLETED)：抢到第一个完成的 Future，取消其余。"""
import time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED


def slow(i: int) -> str:
    time.sleep(0.05 + 0.02 * i)
    return f"worker-{i}"


def main() -> None:
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(slow, i) for i in range(3)]
        done, not_done = wait(futs, return_when=FIRST_COMPLETED)
        winner = next(iter(done)).result()
        print("先完成:", winner)
        for f in not_done:
            f.cancel()
        print("未完成数:", len(not_done))
    assert winner.startswith("worker-")
    print("PASS")


if __name__ == "__main__":
    main()
