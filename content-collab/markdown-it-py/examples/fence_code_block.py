from markdown_it import MarkdownIt
def main():
    md = MarkdownIt()
    src = "```python\nprint(1)\n```\n"
    html = md.render(src)
    assert "<code" in html and "language-python" in html
    print("fence ok")
    print("PASS")
if __name__ == "__main__":
    main()
