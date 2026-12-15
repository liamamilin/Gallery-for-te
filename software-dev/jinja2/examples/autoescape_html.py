"""autoescape：HTML 自动转义。"""
from jinja2 import Environment, select_autoescape


def main() -> None:
    env = Environment(autoescape=select_autoescape(enabled_extensions=("html",), default_for_string=True))
    tpl = env.from_string("{{ payload }}")
    out = tpl.render(payload="<script>x</script>")
    print(out)
    assert out == "&lt;script&gt;x&lt;/script&gt;"
    print("PASS")


if __name__ == "__main__":
    main()
