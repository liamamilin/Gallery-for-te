"""unittest 风格 runner：直接调用 @given 函数。"""
from hypothesis import given, settings
from hypothesis.strategies import integers


@settings(max_examples=25, deadline=None)
@given(integers(), integers())
def test_mul_commutative(a: int, b: int) -> None:
    assert a * b == b * a


def run_tests() -> int:
    tests = [test_mul_commutative]
    for t in tests:
        t()
    return len(tests)


def main() -> None:
    n = run_tests()
    print(f"runner {n}/{n}")
    print("PASS")


if __name__ == "__main__":
    main()
