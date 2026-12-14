"""object_hook：把带 __type__ 的对象还原为自定义结构。"""
import json


def hook(d):
    if d.get("__type__") == "tool":
        return ("tool", d["name"])
    return d


def main() -> None:
    raw = '{"__type__": "tool", "name": "search"}'
    obj = json.loads(raw, object_hook=hook)
    print(obj)
    assert obj == ("tool", "search")
    print("PASS")


if __name__ == "__main__":
    main()
