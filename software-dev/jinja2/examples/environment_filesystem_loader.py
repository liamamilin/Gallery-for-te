"""Environment + FileSystemLoader：从磁盘加载模板。"""
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
TPL = ROOT / "fixtures" / "templates"


def main() -> None:
    env = Environment(loader=FileSystemLoader(str(TPL)), autoescape=False)
    out = env.get_template("hello.html").render(name="Linus")
    print(out)
    assert out == "Hello, Linus!"
    print("PASS")


if __name__ == "__main__":
    main()
