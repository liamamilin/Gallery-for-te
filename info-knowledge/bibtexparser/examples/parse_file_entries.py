"""parse_file 读取 .bib。"""
from pathlib import Path
from bibtexparser import parse_file

BIB = """
@article{a, title = {A}, year = {2021}}
@book{b, title = {B}, year = {2022}}
"""


def main() -> None:
    path = Path("fixtures")
    path.mkdir(exist_ok=True)
    f = path / "demo.bib"
    f.write_text(BIB, encoding="utf-8")
    lib = parse_file(str(f))
    keys = [e.key for e in lib.entries]
    print(f"keys={keys}")
    assert keys == ["a", "b"]
    print("PASS")


if __name__ == "__main__":
    main()
