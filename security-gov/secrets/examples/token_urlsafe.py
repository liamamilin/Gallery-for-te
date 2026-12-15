"""用 secrets.token_urlsafe 生成 URL 安全令牌。"""
import secrets, string
def main() -> None:
    tok = secrets.token_urlsafe(24)
    print(tok)
    assert set(tok) <= set(string.ascii_letters + string.digits + "-_")
    print("PASS")
if __name__ == "__main__":
    main()
