from markdown_it import MarkdownIt
def main():
    md = MarkdownIt()
    html = md.render("# 标题\n\n一段正文。")
    assert "<h1>" in html and "标题" in html
    print("has h1")
    print("PASS")
if __name__ == "__main__":
    main()
