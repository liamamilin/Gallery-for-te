"""复用同一 ThreadPoolExecutor 跑两批任务（避免反复创建销毁）。"""
from concurrent.futures import ThreadPoolExecutor


def double(x: int) -> int:
    return x * 2


def main() -> None:
    with ThreadPoolExecutor(max_workers=2) as ex:
        batch1 = list(ex.map(double, [1, 2, 3]))
        batch2 = list(ex.map(double, [4, 5]))
    print(batch1, batch2)
    assert batch1 == [2, 4, 6] and batch2 == [8, 10]
    print("PASS")


if __name__ == "__main__":
    main()
