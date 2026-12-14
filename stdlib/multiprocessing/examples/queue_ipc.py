"""Queue：跨进程投递任务并回收 ACK。"""
from multiprocessing import Process, Queue


def consumer(inq: Queue, outq: Queue) -> None:
    while True:
        item = inq.get()
        if item is None:
            break
        outq.put(f"ACK:{item}")


def main() -> None:
    inq: Queue = Queue()
    outq: Queue = Queue()
    p = Process(target=consumer, args=(inq, outq))
    p.start()
    for x in ["a", "b", "c"]:
        inq.put(x)
    inq.put(None)
    acks = [outq.get(timeout=2) for _ in range(3)]
    p.join(timeout=5)
    print(f"acks={acks}")
    assert acks == ["ACK:a", "ACK:b", "ACK:c"]
    print("PASS")


if __name__ == "__main__":
    main()

