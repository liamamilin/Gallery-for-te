"""settings(max_examples)：限制用例数。"""
from hypothesis import given, settings
from hypothesis.strategies import integers


@settings(max_examples=20, deadline=None)
@given(integers())
def prop_identity(n: int) -> None:
    assert n == n


def main() -> None:
    prop_identity()
    print("max_examples=20 ok")
    print("PASS")


if __name__ == "__main__":
    main()
