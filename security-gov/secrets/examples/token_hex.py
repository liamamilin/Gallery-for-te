"""用 secrets.token_hex 生成十六进制令牌。"""
import secrets
def main() -> None:
    tok = secrets.token_hex(16)
    print(tok)
    assert len(tok) == 32
    print("PASS")
if __name__ == "__main__":
    main()
