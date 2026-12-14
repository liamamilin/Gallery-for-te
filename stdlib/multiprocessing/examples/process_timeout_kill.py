"""join 超时后 terminate 挂起子进程。"""
import time
from multiprocessing import Process


def hang() -> None:
    time.sleep(30)


def main() -> None:
    p = Process(target=hang)
    p.start()
    p.join(timeout=0.3)
    if p.is_alive():
        p.terminate()
        p.join(timeout=2)
    print(f"alive={p.is_alive()} exitcode={p.exitcode}")
    assert not p.is_alive()
    assert p.exitcode != 0
    print("PASS")


if __name__ == "__main__":
    main()

