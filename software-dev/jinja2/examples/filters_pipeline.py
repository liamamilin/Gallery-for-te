"""内置 filters：upper / join / default。"""
from jinja2 import Template


def main() -> None:
    tpl = Template("{{ items|map('upper')|join('|') }} / {{ missing|default('fallback') }}")
    out = tpl.render(items=["a", "b", "c"])
    print(out)
    assert out == "A|B|C / fallback"
    print("PASS")


if __name__ == "__main__":
    main()
