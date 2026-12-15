#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "Hi"
    m.set_content("plain")
    m.add_alternative("<b>html</b>", subtype="html")
    print(m.get_content_type())
    assert "multipart" in m.get_content_type()
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
