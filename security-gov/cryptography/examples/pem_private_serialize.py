"""把 RSA 私钥序列化为 PEM 再加载。"""
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

def main() -> None:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    print(pem.splitlines()[0].decode())
    loaded = serialization.load_pem_private_key(pem, password=None)
    assert loaded.private_numbers().d == key.private_numbers().d
    print("PASS")

if __name__ == "__main__":
    main()
