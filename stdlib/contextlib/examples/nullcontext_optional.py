"""nullcontext 可选资源。"""
from contextlib import nullcontext
from threading import Lock

def run(use_lock: bool) -> int:
    lock = Lock() if use_lock else None
    cm = lock if lock is not None else nullcontext()
    with cm:
        return 1

def main() -> None:
    assert run(True) == 1 and run(False) == 1
    print("ok")
    print("PASS")

if __name__ == "__main__":
    main()

