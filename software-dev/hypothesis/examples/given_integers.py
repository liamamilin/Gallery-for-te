"""@given(integers)：加法交换律。"""
from hypothesis import given, settings
from hypothesis.strategies import integers


@settings(max_examples=50, deadline=None)
@given(integers(), integers())
def prop_add_commutative(a: int, b: int) -> None:
    assert a + b == b + a


def main() -> None:
    prop_add_commutative()
    print("examples_run ok")
    print("PASS")


if __name__ == "__main__":
    main()
