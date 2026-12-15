#!/usr/bin/env python3
from email.message import EmailMessage
from email import policy
def main():
    m = EmailMessage(policy=policy.SMTP)
    m["From"] = "a@example.com"; m["To"] = "b@example.com"
    m.set_content("x")
    raw = m.as_bytes()
    print("crlf=", b"\r\n" in raw)
    assert b"\r\n" in raw
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
