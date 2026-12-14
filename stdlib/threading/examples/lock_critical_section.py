"""Lock 保护共享计数。"""
from threading import Lock, Thread

counter = 0
lock = Lock()

def bump(n: int) -> None:
    global counter
    for _ in range(n):
        with lock:
            counter += 1

def main() -> None:
    threads = [Thread(target=bump, args=(250,)) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"counter={counter}")
    assert counter == 1000
    print("PASS")

if __name__ == "__main__":
    main()

