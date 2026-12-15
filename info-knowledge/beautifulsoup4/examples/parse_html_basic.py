"""用 html.parser 解析 HTML。"""
from bs4 import BeautifulSoup

HTML = """<!doctype html>
<html><head><title>示例页</title></head>
<body><p>你好，世界</p></body></html>"""


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    title = soup.title.string if soup.title else None
    body = soup.find("p").get_text()
    print(f"title={title}")
    print(f"body={body}")
    assert title == "示例页" and body == "你好，世界"
    print("PASS")


if __name__ == "__main__":
    main()
