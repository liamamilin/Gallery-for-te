"""Semaphore 限流。"""
import time
from threading import Semaphore, Thread

sem = Semaphore(2)
current = 0
peak = 0
lock_peak = __import__("threading").Lock()

def work() -> None:
    global current, peak
    with sem:
        with lock_peak:
            current += 1
            peak = max(peak, current)
        time.sleep(0.05)
        with lock_peak:
            current -= 1

def main() -> None:
    ts = [Thread(target=work) for _ in range(5)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"peak={peak}")
    assert peak == 2
    print("PASS")

if __name__ == "__main__":
    main()

