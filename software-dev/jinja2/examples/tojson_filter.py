"""tojson：dict 转 JSON 文本。"""
import json

from jinja2 import Environment


def main() -> None:
    env = Environment()
    out = env.from_string("{{ data|tojson }}").render(data={"n": 1, "ok": True})
    print(out)
    assert json.loads(out) == {"n": 1, "ok": True}
    print("PASS")


if __name__ == "__main__":
    main()
