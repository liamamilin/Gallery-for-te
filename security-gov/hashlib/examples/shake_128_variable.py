"""用 shake_128 按需输出可变长度摘要。"""
import hashlib

def main() -> None:
    short = hashlib.shake_128(b"gallery-demo").hexdigest(8)
    long = hashlib.shake_128(b"gallery-demo").hexdigest(32)
    print(short)
    print(long)
    assert len(short) == 16 and len(long) == 64 and long.startswith(short)
    print("PASS")

if __name__ == "__main__":
    main()
