"""Library 添加 Entry。"""
from bibtexparser import write_string
from bibtexparser.library import Library
from bibtexparser.model import Entry, Field


def main() -> None:
    lib = Library()
    entry = Entry(
        entry_type="article",
        key="new1",
        fields=[
            Field(key="title", value="新文"),
            Field(key="year", value="2024"),
        ],
    )
    lib.add(entry)
    text = write_string(lib)
    print(text)
    assert "new1" in text and "新文" in text
    print("PASS")


if __name__ == "__main__":
    main()
