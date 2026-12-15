"""extends / block：模板继承。"""
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "fixtures" / "templates"


def main() -> None:
    env = Environment(loader=FileSystemLoader(str(TPL)), autoescape=False)
    html = env.get_template("page.html").render()
    # 抽取可断言片段
    assert "仪表盘" in html and "欢迎" in html
    summary = f"TITLE:仪表盘 BODY:欢迎"
    print(summary)
    print("PASS")


if __name__ == "__main__":
    main()
