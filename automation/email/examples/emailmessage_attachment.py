#!/usr/bin/env python3
from email.message import EmailMessage
def main():
    m = EmailMessage()
    m["Subject"] = "file"
    m.set_content("see attach")
    m.add_attachment(b"data", maintype="text", subtype="plain", filename="note.txt")
    print([p.get_filename() for p in m.iter_attachments()])
    assert any(p.get_filename() == "note.txt" for p in m.iter_attachments())
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
