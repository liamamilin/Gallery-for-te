"""生成并校验 Fernet 密钥格式。"""
from cryptography.fernet import Fernet
import base64

def main() -> None:
    key = Fernet.generate_key()
    print(key.decode())
    assert len(base64.urlsafe_b64decode(key)) == 32
    Fernet(key)
    print("PASS")

if __name__ == "__main__":
    main()
