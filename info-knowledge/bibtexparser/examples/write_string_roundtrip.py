"""write_string 往返。"""
from bibtexparser import parse_string, write_string

BIB = "@article{r1, title = {Round}, year = {2023}}"


def main() -> None:
    lib = parse_string(BIB)
    text = write_string(lib)
    lib2 = parse_string(text)
    keys = [e.key for e in lib2.entries]
    print(f"keys={keys}")
    assert keys == ["r1"]
    print("PASS")


if __name__ == "__main__":
    main()
