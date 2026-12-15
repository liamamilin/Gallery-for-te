#!/usr/bin/env python3
def main():
    import dns.name
    n = dns.name.from_text("www.example.com")
    print("name=", n, "labels=", list(n.labels))
    assert n.labels
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
