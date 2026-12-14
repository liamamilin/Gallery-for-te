"""indent + ensure_ascii：可读中文美化输出。"""
import json


def main() -> None:
    obj = {"tool": "search", "q": "异步扇出"}
    pretty = json.dumps(obj, ensure_ascii=False, indent=2)
    escaped = json.dumps(obj, ensure_ascii=True)
    print(pretty)
    print("escaped:", escaped)
    assert "异步" in pretty and "\\u" in escaped
    print("PASS")


if __name__ == "__main__":
    main()
