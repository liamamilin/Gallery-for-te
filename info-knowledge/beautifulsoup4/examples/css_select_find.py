"""CSS 选择器选取节点。"""
from bs4 import BeautifulSoup

HTML = """
<ul>
  <li class="card" data-id="1"><h2>Alpha</h2></li>
  <li class="card" data-id="2"><h2>Beta</h2></li>
</ul>
"""


def main() -> None:
    soup = BeautifulSoup(HTML, "html.parser")
    titles = [n.get_text(strip=True) for n in soup.select(".card h2")]
    first = soup.select_one(".card h2").get_text(strip=True)
    print(f"titles={titles}")
    assert titles == ["Alpha", "Beta"] and first == "Alpha"
    print("PASS")


if __name__ == "__main__":
    main()
