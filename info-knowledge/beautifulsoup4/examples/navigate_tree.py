"""树导航：parent / sibling / children。"""
from bs4 import BeautifulSoup

HTML = "<ul><li>A</li><li>B</li></ul>"


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    a = soup.find("li", string="A")
    parent_name = a.parent.name
    nxt = a.find_next_sibling("li").get_text(strip=True)
    children = [c.get_text(strip=True) for c in a.parent.find_all("li", recursive=False)][:1]
    print(f"parent={parent_name}")
    print(f"next={nxt}")
    print(f"children={children}")
    assert parent_name == "ul" and nxt == "B" and children == ["A"]
    print("PASS")


if __name__ == "__main__":
    main()
