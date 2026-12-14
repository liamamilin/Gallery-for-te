"""suppress 忽略异常。"""
from contextlib import suppress

def main() -> None:
    with suppress(ValueError):
        int("x")
    print("continued")
    print("PASS")

if __name__ == "__main__":
    main()

