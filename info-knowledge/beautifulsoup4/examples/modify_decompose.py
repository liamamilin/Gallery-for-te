"""删除节点并改写文本。"""
from bs4 import BeautifulSoup

HTML = '<div id="main"><div class="ad">广告</div><p>原文</p></div>'


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    for ad in soup.select("div.ad"):
        ad.decompose()
    soup.find("p").string = "已清洗"
    clean = str(soup.find(id="main"))
    print(f"clean={clean}")
    assert "广告" not in clean and "已清洗" in clean
    print("PASS")


if __name__ == "__main__":
    main()
