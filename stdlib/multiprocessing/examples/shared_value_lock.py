"""Value + Lock：多进程累加。"""
from multiprocessing import Lock, Process, Value


def bump(counter: Value, lock: Lock, n: int) -> None:
    for _ in range(n):
        with lock:
            counter.value += 1


def main() -> None:
    counter = Value("i", 0)
    lock = Lock()
    procs = [Process(target=bump, args=(counter, lock, 100)) for _ in range(4)]
    for p in procs:
        p.start()
    for p in procs:
        p.join(timeout=10)
    print(f"counter={counter.value}")
    assert counter.value == 400
    print("PASS")


if __name__ == "__main__":
    main()

