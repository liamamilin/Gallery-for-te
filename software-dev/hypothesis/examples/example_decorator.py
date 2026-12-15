"""@example：固定回归输入。"""
from hypothesis import example, given, settings
from hypothesis.strategies import integers


@settings(max_examples=20, deadline=None)
@example(0)
@example(-1)
@given(integers())
def prop_double(n: int) -> None:
    assert n + n == 2 * n


def main() -> None:
    prop_double()
    print("example ok")
    print("PASS")


if __name__ == "__main__":
    main()
