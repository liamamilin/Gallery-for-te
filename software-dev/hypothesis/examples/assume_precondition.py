"""assume：过滤 b==0。"""
from hypothesis import assume, given, settings
from hypothesis.strategies import integers


@settings(max_examples=60, deadline=None)
@given(integers(), integers())
def prop_divisible_when_nonzero(a: int, b: int) -> None:
    assume(b != 0)
    assert (a // b) * b + (a % b) == a


def main() -> None:
    prop_divisible_when_nonzero()
    print("assume ok")
    print("PASS")


if __name__ == "__main__":
    main()
