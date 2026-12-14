"""frozen dataclass。"""
from dataclasses import FrozenInstanceError, dataclass

@dataclass(frozen=True)
class Point:
    x: int
    y: int

def main() -> None:
    p = Point(1, 2)
    try:
        p.x = 9  # type: ignore[misc]
        raise AssertionError("should freeze")
    except FrozenInstanceError:
        print("frozen ok")
    print("PASS")

if __name__ == "__main__":
    main()

