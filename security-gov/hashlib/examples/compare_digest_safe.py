"""对 hashlib 摘要用 hmac.compare_digest 做常量时间比较。"""
import hashlib, hmac

def main() -> None:
    a = hashlib.sha256(b"token-a").digest()
    b = hashlib.sha256(b"token-a").digest()
    c = hashlib.sha256(b"token-b").digest()
    print("equal", hmac.compare_digest(a, b))
    print("diff", hmac.compare_digest(a, c))
    assert hmac.compare_digest(a, b) and not hmac.compare_digest(a, c)
    print("PASS")

if __name__ == "__main__":
    main()
