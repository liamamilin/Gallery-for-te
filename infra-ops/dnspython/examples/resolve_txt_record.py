#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve("example.com", "TXT")
        for r in ans:
            print("TXT=", r.to_text()[:120])
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
