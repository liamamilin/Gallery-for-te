"""macro：复用按钮片段。"""
from jinja2 import Template


def main() -> None:
    tpl = Template(
        '{% macro btn(label, cls) %}<button class="{{ cls }}">{{ label }}</button>{% endmacro %}'
        "{{ btn('保存', 'primary') }}"
    )
    out = tpl.render()
    print(out)
    assert out == '<button class="primary">保存</button>'
    print("PASS")


if __name__ == "__main__":
    main()
