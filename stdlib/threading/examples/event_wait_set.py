"""Event 就绪信号。"""
import time
from threading import Event, Thread

ready = Event()
order = []

def worker() -> None:
    ready.wait(timeout=2)
    order.append("work")

def main() -> None:
    t = Thread(target=worker)
    t.start()
    time.sleep(0.05)
    order.append("set")
    ready.set()
    t.join(timeout=2)
    print(f"order={order}")
    assert order == ["set", "work"]
    print("PASS")

if __name__ == "__main__":
    main()

