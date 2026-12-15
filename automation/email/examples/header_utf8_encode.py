#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "主题测试"
    m.set_content("正文")
    raw = m.as_bytes()
    print(raw.splitlines()[0])
    assert b"Subject" in raw
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
