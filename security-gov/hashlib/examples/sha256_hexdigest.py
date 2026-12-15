"""用 hashlib.sha256 对 UTF-8 字符串求十六进制摘要。"""
import hashlib

def main() -> None:
    digest = hashlib.sha256(b"gallery-demo").hexdigest()
    print(digest)
    assert len(digest) == 64
    print("PASS")

if __name__ == "__main__":
    main()
