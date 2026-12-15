from markdown_it import MarkdownIt
def main():
    html = MarkdownIt().renderInline("加 **粗** 文本")
    assert "<strong>" in html and "<p>" not in html
    print("inline ok")
    print("PASS")
if __name__ == "__main__":
    main()
