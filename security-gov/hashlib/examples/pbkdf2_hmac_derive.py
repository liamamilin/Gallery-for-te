"""用 pbkdf2_hmac 从口令派生固定长度密钥。"""
import hashlib, binascii

def main() -> None:
    key = hashlib.pbkdf2_hmac("sha256", b"correct-horse", b"gallery-salt", 100_000, dklen=32)
    print(binascii.hexlify(key).decode())
    assert len(key) == 32
    assert key != hashlib.pbkdf2_hmac("sha256", b"wrong", b"gallery-salt", 100_000, dklen=32)
    print("PASS")

if __name__ == "__main__":
    main()
