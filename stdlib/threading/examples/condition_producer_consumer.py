"""Condition 生产消费。"""
from threading import Condition, Thread

buf: list[str] = []
cv = Condition()
got: list[str] = []

def producer() -> None:
    for x in ["a", "b"]:
        with cv:
            buf.append(x)
            cv.notify()

def consumer(n: int) -> None:
    while len(got) < n:
        with cv:
            while not buf:
                cv.wait(timeout=2)
            got.append(buf.pop(0))

def main() -> None:
    t1 = Thread(target=producer)
    t2 = Thread(target=consumer, args=(2,))
    t2.start()
    t1.start()
    t1.join()
    t2.join()
    print(f"got={got}")
    assert got == ["a", "b"]
    print("PASS")

if __name__ == "__main__":
    main()

