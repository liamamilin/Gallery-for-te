"""@given(text/lists)：拼接长度。"""
from hypothesis import given, settings
from hypothesis.strategies import integers, lists, text


@settings(max_examples=40, deadline=None)
@given(lists(integers()), lists(integers()))
def prop_list_len(xs, ys) -> None:
    assert len(xs + ys) == len(xs) + len(ys)


@settings(max_examples=20, deadline=None)
@given(text(max_size=32))
def prop_text_not_none(s: str) -> None:
    assert s is not None


def main() -> None:
    prop_list_len()
    prop_text_not_none()
    print("lists+text ok")
    print("PASS")


if __name__ == "__main__":
    main()
