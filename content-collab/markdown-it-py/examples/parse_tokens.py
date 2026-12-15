from markdown_it import MarkdownIt
def main():
    tokens = MarkdownIt().parse("## Hello\n\nbody")
    types = [t.type for t in tokens]
    assert "heading_open" in types
    print("tokens has heading_open")
    print("PASS")
if __name__ == "__main__":
    main()
