"""tests + if：defined / even。"""
from jinja2 import Template


def main() -> None:
    tpl = Template(
        "{% if status is defined %}ready{% else %}missing{% endif %} "
        "{% if n is even %}even{% else %}odd{% endif %}"
    )
    out = tpl.render(status="ok", n=2).strip()
    print(out)
    assert out == "ready even"
    print("PASS")


if __name__ == "__main__":
    main()
