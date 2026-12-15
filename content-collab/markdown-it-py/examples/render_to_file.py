from pathlib import Path
from markdown_it import MarkdownIt
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "out.html"
def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = MarkdownIt().render("# 文章标题\n\n正文。")
    OUT.write_text(html, encoding="utf-8")
    assert "文章标题" in OUT.read_text(encoding="utf-8")
    print("wrote html")
    print("PASS")
if __name__ == "__main__":
    main()
