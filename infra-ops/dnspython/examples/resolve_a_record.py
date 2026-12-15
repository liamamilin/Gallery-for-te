#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve("example.com", "A")
        for r in ans:
            print("A=", r.to_text())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
