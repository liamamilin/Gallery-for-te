"""用 secrets.compare_digest 比较令牌。"""
import secrets
def main() -> None:
    a = secrets.token_hex(8)
    c = secrets.token_hex(8)
    while c == a:
        c = secrets.token_hex(8)
    print("match", secrets.compare_digest(a, a))
    print("mismatch", secrets.compare_digest(a, c))
    assert secrets.compare_digest(a, a) and not secrets.compare_digest(a, c)
    print("PASS")
if __name__ == "__main__":
    main()
