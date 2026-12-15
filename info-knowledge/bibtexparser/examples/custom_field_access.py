"""自定义字段访问。"""
from bibtexparser import parse_string

BIB = """
@article{d1,
  title = {Doi Paper},
  doi = {10.1000/xyz},
  url = {https://doi.org/10.1000/xyz}
}
"""


def main() -> None:
    e = parse_string(BIB).entries[0]
    print(f"doi={e['doi']}")
    print(f"url={e['url']}")
    assert e["doi"] == "10.1000/xyz"
    print("PASS")


if __name__ == "__main__":
    main()
