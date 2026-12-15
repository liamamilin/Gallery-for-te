#!/usr/bin/env python3
def main():
    import dns.resolver
    try:
        ans = dns.resolver.resolve_address("8.8.8.8")
        for r in ans:
            print("PTR=", r.to_text())
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
