"""make_dataclass 动态类。"""
from dataclasses import make_dataclass

def main() -> None:
    Row = make_dataclass("Row", [("a", int), ("b", int)])
    r = Row(1, 2)
    print(r)
    assert r.a == 1 and r.b == 2
    print("PASS")

if __name__ == "__main__":
    main()

