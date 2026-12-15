"""Ed25519 签名与验签。"""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def main() -> None:
    private = Ed25519PrivateKey.generate()
    msg = b"ed25519-demo"
    sig = private.sign(msg)
    private.public_key().verify(sig, msg)
    print(len(sig))
    print("PASS")

if __name__ == "__main__":
    main()
