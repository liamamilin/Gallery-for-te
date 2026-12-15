"""get_text 合并文本。"""
from bs4 import BeautifulSoup

HTML = "<article><p> 第一段 </p><p> 第二段 </p></article>"


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    text = soup.article.get_text("|", strip=True)
    print(f"text={text}")
    assert text == "第一段|第二段"
    print("PASS")


if __name__ == "__main__":
    main()
