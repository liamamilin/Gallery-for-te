"""用 blake2b 指定 digest_size 计算短摘要。"""
import hashlib

def main() -> None:
    digest = hashlib.blake2b(b"gallery-demo", digest_size=16).hexdigest()
    print(digest)
    assert len(digest) == 32
    print("PASS")

if __name__ == "__main__":
    main()
