"""用 AESGCM 加密带关联数据 (AAD) 的消息。"""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def main() -> None:
    key = AESGCM.generate_key(bit_length=128)
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)
    ct = aesgcm.encrypt(nonce, b"payload", b"header")
    pt = aesgcm.decrypt(nonce, ct, b"header")
    print(ct.hex()[:32], "...")
    assert pt == b"payload"
    print("PASS")

if __name__ == "__main__":
    main()
