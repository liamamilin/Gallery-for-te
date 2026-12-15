"""prettify 美化输出。"""
from bs4 import BeautifulSoup

HTML = "<div><p>x</p><p>y</p></div>"


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    pretty = soup.prettify()
    lines = [ln for ln in pretty.splitlines() if ln.strip()]
    print(f"lines={len(lines)}")
    print(f"has_div={'<div>' in pretty}")
    assert len(lines) >= 3 and "<div>" in pretty
    print("PASS")


if __name__ == "__main__":
    main()
