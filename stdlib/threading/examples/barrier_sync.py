"""Barrier 阶段同步。"""
from threading import Barrier, Lock, Thread

barrier = Barrier(3)
passed = 0
lock = Lock()

def work() -> None:
    global passed
    barrier.wait(timeout=2)
    with lock:
        passed += 1

def main() -> None:
    ts = [Thread(target=work) for _ in range(3)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"passed={passed}")
    assert passed == 3
    print("PASS")

if __name__ == "__main__":
    main()

