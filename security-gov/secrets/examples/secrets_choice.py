"""用 secrets.choice 从字符表安全抽取密码字符。"""
import secrets, string
def main() -> None:
    alphabet = string.ascii_letters + string.digits
    password = "".join(secrets.choice(alphabet) for _ in range(16))
    print(password)
    assert len(password) == 16
    print("PASS")
if __name__ == "__main__":
    main()
