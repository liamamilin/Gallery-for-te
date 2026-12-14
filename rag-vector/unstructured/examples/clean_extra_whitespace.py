"""clean_extra_whitespace 压缩多余空白。"""
from unstructured.cleaners.core import clean_extra_whitespace


def main() -> None:
    raw = "Hello   world\n\n\tGallery"
    cleaned = clean_extra_whitespace(raw)
    print(repr(cleaned))
    assert "  " not in cleaned
    assert "Hello" in cleaned and "Gallery" in cleaned
    print("PASS")


if __name__ == "__main__":
    main()
