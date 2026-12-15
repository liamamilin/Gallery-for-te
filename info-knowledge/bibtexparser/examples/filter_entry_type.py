"""按类型过滤。"""
from bibtexparser import parse_string

BIB = """
@article{x1, title = {A}, year = {2020}}
@book{x2, title = {B}, year = {2019}}
"""


def main() -> None:
    lib = parse_string(BIB)
    articles = [e.key for e in lib.entries if e.entry_type == "article"]
    print(f"articles={articles}")
    assert articles == ["x1"]
    print("PASS")


if __name__ == "__main__":
    main()
