#!/usr/bin/env python3
from email.message import EmailMessage
from email import message_from_bytes, policy
def main():
    m = EmailMessage()
    m["Subject"] = "Hi"
    m.set_content("body")
    parsed = message_from_bytes(m.as_bytes(), policy=policy.default)
    print("Subject=", parsed["Subject"])
    assert parsed["Subject"] == "Hi"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
