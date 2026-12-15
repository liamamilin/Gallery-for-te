from markdown_it import MarkdownIt
def main():
    src = "# 忽略\n\n## 小节A\n\nx\n\n## 小节B\n"
    tokens = MarkdownIt().parse(src)
    headings = []
    for i, t in enumerate(tokens):
        if t.type == "heading_open" and t.tag == "h2":
            inline = tokens[i + 1]
            headings.append(inline.content)
    assert headings == ["小节A", "小节B"]
    print(f"headings={headings}")
    print("PASS")
if __name__ == "__main__":
    main()
