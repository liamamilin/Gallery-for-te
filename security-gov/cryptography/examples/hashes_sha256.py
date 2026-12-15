"""用 hazmat.hashes.Hash(SHA256) 计算摘要。"""
from cryptography.hazmat.primitives import hashes

def main() -> None:
    digest = hashes.Hash(hashes.SHA256())
    digest.update(b"gallery")
    digest.update(b"-demo")
    out = digest.finalize()
    print(out.hex())
    assert len(out) == 32
    print("PASS")

if __name__ == "__main__":
    main()
