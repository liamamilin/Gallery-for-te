from markdown_it import MarkdownIt
def main():
    md = MarkdownIt().disable(["emphasis"])
    html = md.render("这是 *不是斜体* 文本")
    assert "<em>" not in html
    print("emphasis disabled")
    print("PASS")
if __name__ == "__main__":
    main()
