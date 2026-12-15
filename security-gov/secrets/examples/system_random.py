"""用 secrets.SystemRandom 生成安全浮点与整数。"""
import secrets
def main() -> None:
    rng = secrets.SystemRandom()
    f, i = rng.random(), rng.randint(1, 100)
    print(f, i)
    assert 0.0 <= f < 1.0 and 1 <= i <= 100
    print("PASS")
if __name__ == "__main__":
    main()
