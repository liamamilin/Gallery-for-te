"""RSA-PSS 签名并验签。"""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def main() -> None:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    message = b"gallery-sign"
    pad = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH)
    sig = key.sign(message, pad, hashes.SHA256())
    key.public_key().verify(sig, message, pad, hashes.SHA256())
    print(len(sig))
    print("PASS")

if __name__ == "__main__":
    main()
