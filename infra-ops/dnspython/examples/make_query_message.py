#!/usr/bin/env python3
def main():
    import dns.message
    import dns.rdatatype
    q = dns.message.make_query("example.com", dns.rdatatype.A)
    text = q.to_text()
    print(text)
    assert "QUESTION" in text or "example.com" in text
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
