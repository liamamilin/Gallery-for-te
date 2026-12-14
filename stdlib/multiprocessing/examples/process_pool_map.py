"""Pool.map：多进程批量映射。"""
from multiprocessing import Pool


def square(x: int) -> int:
    return x * x


def main() -> None:
    data = list(range(5))
    with Pool(processes=2) as pool:
        out = pool.map(square, data)
    print(out)
    assert out == [0, 1, 4, 9, 16]
    print("PASS")


if __name__ == "__main__":
    main()

