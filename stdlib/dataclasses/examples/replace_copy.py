"""dataclasses.replace。"""
from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Point:
    x: int
    y: int

def main() -> None:
    p = Point(1, 2)
    q = replace(p, x=9)
    print(f"old={p.x} new={q.x}")
    assert p.x == 1 and q == Point(9, 2)
    print("PASS")

if __name__ == "__main__":
    main()

