"""RLock 可重入。"""
from threading import RLock

lock = RLock()
value = 0

def inner() -> None:
    global value
    with lock:
        value += 1

def outer() -> None:
    global value
    with lock:
        value += 1
        inner()
        value += 1

def main() -> None:
    outer()
    print(f"value={value}")
    assert value == 3
    print("PASS")

if __name__ == "__main__":
    main()

