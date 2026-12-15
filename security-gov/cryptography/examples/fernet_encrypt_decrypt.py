"""用 Fernet 对称加密再解密还原明文。"""
from cryptography.fernet import Fernet

def main() -> None:
    f = Fernet(Fernet.generate_key())
    token = f.encrypt(b"gallery-secret")
    plain = f.decrypt(token)
    print(token[:24], "...")
    print(plain)
    assert plain == b"gallery-secret"
    print("PASS")

if __name__ == "__main__":
    main()
