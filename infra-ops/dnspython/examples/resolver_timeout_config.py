#!/usr/bin/env python3
def main():
    import dns.resolver
    r = dns.resolver.Resolver(configure=True)
    r.lifetime = 3.0
    r.timeout = 2.0
    print("timeout=", r.timeout, "lifetime=", r.lifetime)
    try:
        ans = r.resolve("example.com", "A")
        print("n=", len(ans))
        print("OK")
    except Exception as e:
        print("SKIP:", type(e).__name__, e)
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
