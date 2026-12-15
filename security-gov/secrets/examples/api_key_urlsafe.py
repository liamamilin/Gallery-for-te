"""组合 token_urlsafe 生成带前缀的 API Key。"""
import secrets
def main() -> None:
    key = "gk_" + secrets.token_urlsafe(32)
    print(key)
    assert key.startswith("gk_")
    print("PASS")
if __name__ == "__main__":
    main()
