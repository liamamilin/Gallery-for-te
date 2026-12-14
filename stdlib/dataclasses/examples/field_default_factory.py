"""default_factory 避免共享可变默认值。"""
from dataclasses import dataclass, field

@dataclass
class Item:
    name: str
    tags: list[str] = field(default_factory=list)

def main() -> None:
    a, b = Item("a"), Item("b")
    a.tags.append("x")
    assert b.tags == []
    print("ok isolated")
    print("PASS")

if __name__ == "__main__":
    main()

