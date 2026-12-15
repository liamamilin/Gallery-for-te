#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m.set_content("payload-" * 10)
    n = len(m.as_bytes())
    print("n=", n)
    assert n > 50
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
