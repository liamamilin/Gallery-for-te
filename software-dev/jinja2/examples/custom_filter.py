"""自定义 filter：slug 规范化。"""
import re

from jinja2 import Environment


def slug(value: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower())
    return s.strip("-")


def main() -> None:
    env = Environment()
    env.filters["slug"] = slug
    out = env.from_string("{{ title|slug }}").render(title="Hello World!")
    print(out)
    assert out == "hello-world"
    print("PASS")


if __name__ == "__main__":
    main()
