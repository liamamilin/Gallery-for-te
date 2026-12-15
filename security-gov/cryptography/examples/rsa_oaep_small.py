"""RSA-OAEP 加密短消息并解密。"""
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

def main() -> None:
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public = private.public_key()
    message = b"small-msg"
    pad = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    ct = public.encrypt(message, pad)
    pt = private.decrypt(ct, pad)
    print(len(ct), pt)
    assert pt == message
    print("PASS")

if __name__ == "__main__":
    main()
