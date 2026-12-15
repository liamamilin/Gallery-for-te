"""note：附加调试信息。"""
from hypothesis import given, note, settings
from hypothesis.strategies import integers


@settings(max_examples=30, deadline=None)
@given(integers(min_value=-20, max_value=20))
def prop_abs_nonneg(n: int) -> None:
    note(f"n={n}")
    assert abs(n) >= 0


def main() -> None:
    prop_abs_nonneg()
    print("note ok")
    print("PASS")


if __name__ == "__main__":
    main()
