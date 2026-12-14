"""imap_unordered：按完成顺序取结果。"""
import time
from multiprocessing import Pool


def work(item):
    n, delay = item
    time.sleep(delay)
    return n * n


def main() -> None:
    tasks = [(2, 0.15), (1, 0.05), (0, 0.01)]
    with Pool(3) as pool:
        got = list(pool.imap_unordered(work, tasks))
    print(f"got={set(got)}")
    assert set(got) == {0, 1, 4}
    print("PASS")


if __name__ == "__main__":
    main()

