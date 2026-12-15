"""for / loop.index：编号列表。"""
from jinja2 import Template


def main() -> None:
    tpl = Template("{% for x in items %}{{ loop.index }}:{{ x }}\n{% endfor %}")
    out = tpl.render(items=["alpha", "beta"])
    print(out, end="")
    assert out.splitlines() == ["1:alpha", "2:beta"]
    print("PASS")


if __name__ == "__main__":
    main()
