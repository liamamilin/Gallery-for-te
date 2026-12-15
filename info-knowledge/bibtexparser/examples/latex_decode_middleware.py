
"""LatexDecodingMiddleware。"""
from bibtexparser import parse_string
from bibtexparser.middlewares import LatexDecodingMiddleware

BIB = r"""
@article{a, title = {Caf\'{e}}}
"""


def main() -> None:
    lib = parse_string(BIB, append_middleware=[LatexDecodingMiddleware()])
    title = lib.entries[0]["title"]
    print(f"title={title}")
    assert title == "Café"
    print("PASS")


if __name__ == "__main__":
    main()
