#!/usr/bin/env python3
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
def main():
    msg = MIMEMultipart("mixed")
    msg["Subject"] = "M"
    msg.attach(MIMEText("hello", "plain", "utf-8"))
    print(msg.get_content_type())
    assert msg.get_content_type() == "multipart/mixed"
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
