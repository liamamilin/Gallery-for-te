"""parse_string 基本解析。"""
from bibtexparser import parse_string

BIB = """
@article{key1,
  author = {Doe, John},
  title = {Hello},
  year = {2020}
}
"""


def main() -> None:
    lib = parse_string(BIB)
    e = lib.entries[0]
    title = e["title"]
    print(f"key={e.key} title={title}")
    assert e.key == "key1" and title == "Hello"
    print("PASS")


if __name__ == "__main__":
    main()
