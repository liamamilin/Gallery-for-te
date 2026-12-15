"""jinja2.Template：字符串模板渲染。"""
from jinja2 import Template


def main() -> None:
    tpl = Template("你好，{{ name }}")
    out = tpl.render(name="Ada")
    print(out)
    assert out == "你好，Ada"
    print("PASS")


if __name__ == "__main__":
    main()
