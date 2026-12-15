#!/usr/bin/env python3
def main():
    import dns.rdatatype
    for name in ("A", "MX", "TXT"):
        print(name, "=", int(dns.rdatatype.from_text(name)))
    assert int(dns.rdatatype.from_text("A")) == 1
    print("OK")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
