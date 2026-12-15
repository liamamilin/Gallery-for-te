"""@composite：有序区间。"""
from hypothesis import given, settings
from hypothesis.strategies import composite, integers


@composite
def ordered_pair(draw):
    a = draw(integers(min_value=-50, max_value=50))
    b = draw(integers(min_value=-50, max_value=50))
    low, high = (a, b) if a <= b else (b, a)
    return low, high


@settings(max_examples=40, deadline=None)
@given(ordered_pair())
def prop_ordered(pair) -> None:
    low, high = pair
    assert low <= high


def main() -> None:
    prop_ordered()
    print("composite ok")
    print("PASS")


if __name__ == "__main__":
    main()
