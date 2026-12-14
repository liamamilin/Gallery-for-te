"""default=：编码 datetime / set 等默认不可序列化对象。"""
import json
from datetime import datetime, timezone


def default(o):
    if isinstance(o, datetime):
        return o.isoformat()
    if isinstance(o, set):
        return sorted(o)
    raise TypeError(type(o))


def main() -> None:
    obj = {"ts": datetime(2026, 12, 14, tzinfo=timezone.utc), "tags": {"a", "b"}}
    s = json.dumps(obj, default=default)
    print(s)
    back = json.loads(s)
    assert back["ts"].startswith("2026-12-14") and back["tags"] == ["a", "b"]
    print("PASS")


if __name__ == "__main__":
    main()
