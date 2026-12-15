"""用 secrets.randbelow 生成 [0, n) 安全整数。"""
import secrets
def main() -> None:
    values = [secrets.randbelow(1000) for _ in range(20)]
    print(values[:5])
    assert all(0 <= v < 1000 for v in values)
    print("PASS")
if __name__ == "__main__":
    main()
