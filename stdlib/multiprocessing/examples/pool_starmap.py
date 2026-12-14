"""Pool.starmap：多参数映射。"""
from multiprocessing import Pool


def add(a: int, b: int) -> int:
    return a + b


def main() -> None:
    pairs = [(1, 2), (3, 4), (5, 6)]
    with Pool(2) as pool:
        out = pool.starmap(add, pairs)
    print(out)
    assert out == [3, 7, 11]
    print("PASS")


if __name__ == "__main__":
    main()

