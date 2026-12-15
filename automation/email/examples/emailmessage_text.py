#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["From"] = "a@example.com"; m["To"] = "b@example.com"; m["Subject"] = "Hi"
    m.set_content("Hello")
    s = m.as_string()
    print(s)
    assert "Hello" in s
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
