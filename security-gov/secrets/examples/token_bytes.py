"""用 secrets.token_bytes 生成原始随机字节。"""
import secrets
def main() -> None:
    raw = secrets.token_bytes(32)
    print(raw.hex())
    assert len(raw) == 32 and raw != secrets.token_bytes(32)
    print("PASS")
if __name__ == "__main__":
    main()
