"""基本 dataclass。"""
from dataclasses import dataclass

@dataclass
class Point:
    x: int
    y: int

def main() -> None:
    a = Point(1, 2)
    b = Point(1, 2)
    print(a, f"equal={a == b}")
    assert a == b and repr(a).startswith("Point")
    print("PASS")

if __name__ == "__main__":
    main()

