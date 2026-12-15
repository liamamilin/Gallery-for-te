"""entries_dict 索引。"""
from bibtexparser import parse_string

BIB = """
@article{k9, title = {Indexed}, year = {2021}}
@article{k8, title = {Other}, year = {2020}}
"""


def main() -> None:
    lib = parse_string(BIB)
    e = lib.entries_dict["k9"]
    print(f"title={e['title']}")
    assert e["title"] == "Indexed"
    print("PASS")


if __name__ == "__main__":
    main()
