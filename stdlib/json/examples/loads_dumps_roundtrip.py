"""json.loads / dumps：字典往返。"""
import json


def main() -> None:
    obj = {"role": "user", "content": "你好"}
    s = json.dumps(obj, ensure_ascii=False)
    back = json.loads(s)
    print(s)
    print(back)
    assert back == obj
    print("PASS")


if __name__ == "__main__":
    main()
