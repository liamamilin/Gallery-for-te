"""include：嵌入局部模板。"""
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "fixtures" / "templates"


def main() -> None:
    env = Environment(loader=FileSystemLoader(str(TPL)), autoescape=False)
    out = env.get_template("main.html").render(site="站点", body="正文").strip()
    print(out)
    assert out == "HEADER:站点 BODY:正文"
    print("PASS")


if __name__ == "__main__":
    main()
