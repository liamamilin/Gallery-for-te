"""StrictUndefined：缺失变量立即失败。"""
from jinja2 import Environment, StrictUndefined, UndefinedError


def main() -> None:
    env = Environment(undefined=StrictUndefined)
    ok = env.from_string("{{ name }}").render(name="ok")
    raised = False
    try:
        env.from_string("{{ missing }}").render()
    except UndefinedError:
        raised = True
    print(ok, "raised" if raised else "no")
    assert ok == "ok" and raised
    print("PASS")


if __name__ == "__main__":
    main()
