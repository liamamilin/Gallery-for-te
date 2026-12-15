"""列出 hashlib.algorithms_guaranteed 并确认 sha256 可用。"""
import hashlib

def main() -> None:
    names = sorted(hashlib.algorithms_guaranteed)
    print(names)
    assert "sha256" in hashlib.algorithms_guaranteed
    assert hashlib.new("sha256", b"x").hexdigest()
    print("PASS")

if __name__ == "__main__":
    main()
