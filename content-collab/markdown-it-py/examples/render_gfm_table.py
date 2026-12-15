from markdown_it import MarkdownIt
def main():
    md = MarkdownIt("commonmark").enable("table")
    src = "| A | B |\n|---|---|\n| 1 | 2 |\n"
    html = md.render(src)
    assert "<table>" in html
    print("has table")
    print("PASS")
if __name__ == "__main__":
    main()
