"""hypothesis.find：搜索偶数。"""
from hypothesis import find
from hypothesis.strategies import integers


def main() -> None:
    n = find(integers(min_value=0, max_value=1000), lambda x: x % 2 == 0)
    print("found", "even" if n % 2 == 0 else "odd", n)
    assert n % 2 == 0
    print("PASS")


if __name__ == "__main__":
    main()
