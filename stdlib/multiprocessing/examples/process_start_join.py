"""Process 启动与 join：子进程计算后经 Queue 回传。"""
from multiprocessing import Process, Queue


def worker(n: int, q: Queue) -> None:
    q.put(sum(i * i for i in range(n)))


def main() -> None:
    q: Queue = Queue()
    p = Process(target=worker, args=(10, q))
    p.start()
    p.join(timeout=5)
    assert p.exitcode == 0
    total = q.get(timeout=1)
    print(f"child sum={total}")
    assert total == sum(i * i for i in range(10))
    print("PASS")


if __name__ == "__main__":
    main()

