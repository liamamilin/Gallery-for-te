"""sort_keys + separators：稳定紧凑输出，便于缓存键。"""
import json


def main() -> None:
    obj = {"b": 2, "a": 1}
    s = json.dumps(obj, sort_keys=True, separators=(",", ":"))
    print(s)
    assert s == '{"a":1,"b":2}'
    print("PASS")


if __name__ == "__main__":
    main()
