"""用 hashlib.sha3_256 得到原始字节摘要。"""
import hashlib

def main() -> None:
    raw = hashlib.sha3_256(b"gallery-demo").digest()
    print(raw.hex())
    assert len(raw) == 32
    assert raw != hashlib.sha256(b"gallery-demo").digest()
    print("PASS")

if __name__ == "__main__":
    main()
